"""Compute per-lunation month-start days for Jerusalem, with an optional Delta-T shift.

Reuses the logic of tools/build/astro_tables.py (Yallop q at 'best time', observer,
local mean solar time, PyEphem historical year numbering: no year 0, -700 = 700 BCE).
That file runs on import, so the needed functions are re-implemented here verbatim
(with the Delta-T shift added as an effective longitude offset).

Delta-T shift: if the true Delta-T is larger than PyEphem's by s hours, the Earth has
rotated 15*s degrees less at a given dynamical time. This is equivalent to placing the
model observer at longitude 35.235 - 15*s, and local mean time = UT + lon_eff/15 h.

Usage: python3 -I compute_lunations.py START_YEAR END_YEAR SHIFT_HOURS OUT.tsv [NPROC]
Output columns (day numbers are integer civil-day numbers: JDN of the local civil date):
 conj_ephem  conj_jd  conj_day  B_day  B_q  C_day  C_q  last_day  last_q
  B_day / C_day : civil date whose EVENING first shows the crescent (q > -0.014 / > -0.160)
  last_day      : civil date of the last MORNING the old crescent is visible (q > -0.014),
                  sunrise strictly before conjunction.
"""
import ephem, math, sys
from multiprocessing import Pool

LAT, LON0, EL = '31.778', 35.235, 750
DUBLIN = 2415020  # ephem.Date 0 == JD 2415020.0


def make_ctx(shift_h):
    lon = LON0 - 15.0 * shift_h
    return lon, lon / 360.0


def obs(date, lon):
    o = ephem.Observer(); o.lat = LAT; o.lon = str(lon); o.elevation = EL
    o.pressure = 0; o.horizon = '-0:34'; o.date = date
    return o


def yallop(o_date, lon, evening=True):
    """Same as astro_tables.yallop, with the observer longitude as a parameter."""
    sun = ephem.Sun(); moon = ephem.Moon()
    o = obs(o_date, lon)
    if evening:
        ss = o.next_setting(sun, start=o_date - 0.5); o.date = ss
        try: ms = o.next_setting(moon, start=ss - 0.2)
        except Exception: return None
        if ms < ss: return dict(q=-9, t=ss, ev=ss)
        lag = ms - ss; tb = ss + 4 / 9 * lag; ev = ss
    else:
        sr = o.next_rising(sun, start=o_date - 0.5); o.date = sr
        try: mr = o.previous_rising(moon, start=sr + 0.2)
        except Exception: return None
        if mr > sr: return dict(q=-9, t=sr, ev=sr)
        lag = sr - mr; tb = sr - 4 / 9 * lag; ev = sr
    o2 = obs(tb, lon); o2.horizon = '0'
    sun.compute(o2); moon.compute(o2)
    arcv = math.degrees(moon.alt - sun.alt)
    arcl = math.degrees(ephem.separation(moon, sun))
    sd = math.degrees(moon.radius) * 60
    W = sd * (1 - math.cos(math.radians(arcl)))
    q = (arcv - (11.8371 - 6.3226 * W + 0.7319 * W ** 2 - 0.1018 * W ** 3)) / 10
    return dict(q=q, t=tb, ev=ev)


def daynum(t, local):  # integer civil day (JDN of local civil date)
    return int(math.floor(t + local + 0.5)) + DUBLIN


def lunation(nm, lon, local):
    base = ephem.Date(math.floor(nm + local + 0.5) - 0.5 - local + 0.75)  # local 18:00 conj. day
    B = C = None
    for k in range(0, 5):
        r = yallop(base + k, lon, True)
        if r is None: continue
        if C is None and r['q'] > -0.160: C = r
        if B is None and r['q'] > -0.014: B = r
        if B is not None: break
    mbase = ephem.Date(math.floor(nm + local + 0.5) - 0.5 - local + 0.25)  # local 06:00 conj. day
    last = None
    for k in range(0, 5):
        r = yallop(mbase - k, lon, False)
        if r and r['ev'] < nm and r['q'] > -0.014: last = r; break
    f = lambda r: (str(daynum(r['ev'], local)), f"{r['q']:.3f}") if r else ('', '')
    return '\t'.join([f'{float(nm):.6f}', f'{ephem.julian_date(nm):.4f}', str(daynum(nm, local)),
                      *f(B), *f(C), *f(last)])


def chunk(args):
    y0, y1, shift = args
    lon, local = make_ctx(shift)
    start = ephem.Date(f'{y0}/1/1'); end = ephem.Date(f'{y1}/1/1')
    out = []; nm = ephem.next_new_moon(start)
    while nm < end:
        out.append(lunation(nm, lon, local))
        nm = ephem.next_new_moon(nm + 1)
    return out


def years_between(a, b, step):
    ys = []; y = a
    while y < b:
        n = y + step
        if y < 0 <= n: n += 1  # skip year 0
        ys.append((y, min(n, b))); y = min(n, b)
    return ys


if __name__ == '__main__':
    y0, y1, shift, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    npr = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    jobs = [(a, b, shift) for a, b in years_between(y0, y1, 50)]
    with Pool(npr) as p:
        res = p.map(chunk, jobs)
    hdr = 'conj_ephem\tconj_jd\tconj_day\tB_day\tB_q\tC_day\tC_q\tlast_day\tlast_q'
    with open(out, 'w') as fh:
        fh.write(hdr + '\n')
        for r in res:
            for line in r: fh.write(line + '\n')
    print(out, sum(len(r) for r in res), 'lunations')
