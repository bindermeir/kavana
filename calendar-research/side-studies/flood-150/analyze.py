"""Search for 150-day (2/17 -> 7/17) windows under four month models, two counting
conventions and five Delta-T shifts; evaluate the text's other dates jointly.
Inputs: data/lun_shift_{s}h.tsv from compute_lunations.py.
Outputs: candidates.tsv, data/summary.json (numbers used in REPORT.md).
Run: python3 -I analyze.py
"""
import csv, json, math, ephem
from collections import defaultdict, Counter

DUB = 2415020
SHIFTS = [0, 2, -2, 4, -4, 1, -1]
STRESS = [0, 2, -2, 4, -4]
MODELS = {  # month day-1 = this civil day (for B/C: the civil date whose evening opens day 1)
    'B': ('B_day', 0), 'C': ('C_day', 0), 'conj+1': ('conj_day', 1), 'last+1': ('last_day', 1),
    # variants: an observing calendar never lets a month exceed 30 days (day 31 is forced to be day 1)
    'B-cap30': ('B_day', 0), 'C-cap30': ('C_day', 0)}


def starts(lun, model):
    col, add = MODELS[model]
    S = [r[col] + add for r in lun]
    if model.endswith('cap30'):
        for i in range(1, len(S)):
            if S[i] - S[i - 1] > 30: S[i] = S[i - 1] + 30
    return S
CONV = {'exclusive': 150, 'inclusive': 149}
WEEK = ['שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שבת', 'ראשון']
CUT_YEAR_DN = None  # day number of 1000/01/01 BCE, set below


def dn_to_date(dn):
    y, m, d = ephem.Date(dn - DUB - 0.5).triple()
    return y, m, int(round(d))


def fmt(dn):
    y, m, d = dn_to_date(dn); return f'{y}/{m:02d}/{d:02d}'


def wd(dn): return WEEK[dn % 7]


def load(shift):
    rows = list(csv.DictReader(open(f'data/lun_shift_{shift}h.tsv'), delimiter='\t'))
    return [dict(conj_jd=float(r['conj_jd']), **{k: int(r[k]) for k in ('conj_day', 'B_day', 'C_day', 'last_day')}) for r in rows]


# equinoxes (day numbers, Jerusalem local mean time, unshifted)
LOCAL = 35.235 / 360
def eq_days(fn):
    out = []; d = ephem.Date('-3502/1/1'); end = ephem.Date('73/1/1')
    while d < end:
        e = fn(d); out.append(int(math.floor(e + LOCAL + 0.5)) + DUB); d = ephem.Date(e + 300)
    return out
VERN = eq_days(ephem.next_vernal_equinox)
AUT = eq_days(ephem.next_autumnal_equinox)


def nearest(lst, x):
    return min(lst, key=lambda e: abs(e - x))


CUT_YEAR_DN = int(math.floor(ephem.Date('-1000/1/1') + 0.5)) + DUB
START_DN = int(math.floor(ephem.Date('-3500/1/1') + 0.5)) + DUB
END_DN = int(math.floor(ephem.Date('71/1/1') + 0.5)) + DUB


def find(lun, model, target):
    S = starts(lun, model)
    res = []
    for k in range(len(S) - 15):
        if S[k + 6] - S[k + 1] != target: continue
        s1 = S[k]; s2 = S[k + 1]
        res.append(dict(k=k, conj_jd=lun[k]['conj_jd'], S=S, s1=s1))
    return S, res


def describe(S, k, model, conv, shift, lun):
    m2 = S[k + 1]; d217 = m2 + 16; d717 = S[k + 6] + 16; d1001 = S[k + 9]
    lens = [S[k + i + 1] - S[k + i] for i in range(0, 7)]  # months 1..7
    inc = 1 if conv == 'inclusive' else 0
    out = {}
    for n in (12, 13):
        y601 = S[k + n]; d227 = S[k + n + 1] + 26
        D = d227 - d217
        out[n] = dict(y601=y601, D=D, count=D + inc)
    vE = nearest(VERN, S[k]); aE = nearest(AUT, S[k])
    dV, dA = S[k] - vE, S[k] - aE
    def season_ok(E_list, off):
        if abs(off) > 30: return False, ''
        opts = []
        for n in (12, 13):
            e2 = nearest(E_list, S[k + n])
            if e2 > nearest(E_list, S[k]) and abs(S[k + n] - e2) <= 30: opts.append(str(n))
        return True, '/'.join(opts)
    vok, vopt = season_ok(VERN, dV); aok, aopt = season_ok(AUT, dA)
    y = dn_to_date(S[k])[0]
    return dict(model=model, conv=conv, shift=shift, k=k, year=y,
                era=('לפנה"ס' if y < 0 else 'לספירה'), conj_jd=round(lun[k]['conj_jd'], 3),
                m1=fmt(S[k]), m1_dn=S[k], d217=fmt(d217), d217_jdn=d217, d217_wd=wd(d217),
                d717=fmt(d717), d717_jdn=d717, d717_wd=wd(d717), d1001=fmt(d1001),
                lens=','.join(map(str, lens)),
                y601_12=fmt(out[12]['y601']), D12=out[12]['D'], count12=out[12]['count'],
                y601_13=fmt(out[13]['y601']), D13=out[13]['D'], count13=out[13]['count'],
                solar365_12=out[12]['count'] == 365, solar365_13=out[13]['count'] == 365,
                dVern=dV, dAut=dA, vern_ok=vok, vern_601_months=vopt, aut_ok=aok, aut_601_months=aopt,
                pre1000=S[k] < CUT_YEAR_DN)


def main():
    luns = {s: load(s) for s in SHIFTS}
    # map shifted lunations to the shift-0 index (same conjunction)
    base_jd = [r['conj_jd'] for r in luns[0]]
    for s in SHIFTS: assert len(luns[s]) == len(base_jd) and all(abs(a['conj_jd'] - b) < 1e-3 for a, b in zip(luns[s], base_jd))
    allc = []; sets = defaultdict(set)
    for s in SHIFTS:
        for model in MODELS:
            for conv, tgt in CONV.items():
                S, res = find(luns[s], model, tgt)
                for c in res:
                    d = describe(S, c['k'], model, conv, s, luns[s]); allc.append(d)
                    sets[(model, conv, s)].add(c['k'])
    # robustness: same lunation k a candidate at every shift
    for d in allc:
        d['robust_all_shifts'] = all(d['k'] in sets[(d['model'], d['conv'], s)] for s in STRESS)
        d['robust_pm1h'] = all(d['k'] in sets[(d['model'], d['conv'], s)] for s in (0, 1, -1))
        d['robust_pm2h'] = all(d['k'] in sets[(d['model'], d['conv'], s)] for s in (0, 2, -2))
    cols = ['model', 'conv', 'shift', 'k', 'year', 'era', 'conj_jd', 'm1', 'm1_dn', 'd217', 'd217_jdn', 'd217_wd',
            'd717', 'd717_jdn', 'd717_wd', 'd1001', 'lens', 'y601_12', 'D12', 'count12', 'y601_13', 'D13', 'count13',
            'solar365_12', 'solar365_13', 'dVern', 'dAut', 'vern_ok', 'vern_601_months', 'aut_ok', 'aut_601_months',
            'pre1000', 'robust_pm1h', 'robust_pm2h', 'robust_all_shifts']
    with open('candidates.tsv', 'w') as f:
        f.write('\t'.join(cols) + '\n')
        for d in sorted(allc, key=lambda d: (d['shift'] != 0, d['shift'], d['model'], d['conv'], d['k'])):
            f.write('\t'.join(str(d[c]) for c in cols) + '\n')
    # summary
    span_pre = (CUT_YEAR_DN - START_DN) / 36524.25; span_post = (END_DN - CUT_YEAR_DN) / 36524.25
    summ = {'centuries_pre1000': span_pre, 'centuries_post1000': span_post, 'n_lunations': len(base_jd)}
    tab = {}
    for model in MODELS:
        for conv in CONV:
            c0 = [d for d in allc if d['model'] == model and d['conv'] == conv and d['shift'] == 0]
            pre = [d for d in c0 if d['pre1000']]; post = [d for d in c0 if not d['pre1000']]
            key = f'{model}|{conv}'
            tab[key] = dict(
                total=len(c0), pre=len(pre), post=len(post),
                per_century_pre=len(pre) / span_pre, per_century_post=len(post) / span_post,
                per_shift_pre={s: sum(1 for d in allc if d['model'] == model and d['conv'] == conv and d['shift'] == s and d['pre1000']) for s in SHIFTS},
                robust_all_pre=sum(1 for d in pre if d['robust_all_shifts']),
                robust_pm2_pre=sum(1 for d in pre if d['robust_pm2h']),
                robust_all_post=sum(1 for d in post if d['robust_all_shifts']),
                robust_pm1_pre=sum(1 for d in pre if d['robust_pm1h']), robust_pm1_post=sum(1 for d in post if d['robust_pm1h']),
                robust_pm2_post=sum(1 for d in post if d['robust_pm2h']),
                vern=sum(d['vern_ok'] for d in c0), aut=sum(d['aut_ok'] for d in c0),
                vern_post=sum(d['vern_ok'] for d in post), aut_post=sum(d['aut_ok'] for d in post),
                vern_robust_pre=sum(d['vern_ok'] and d['robust_all_shifts'] for d in pre),
                aut_robust_pre=sum(d['aut_ok'] and d['robust_all_shifts'] for d in pre),
                D12=dict(Counter(d['D12'] for d in c0)), D13=dict(Counter(d['D13'] for d in c0)),
                solar12=sum(d['solar365_12'] for d in c0), solar13=sum(d['solar365_13'] for d in c0),
                vern_solar12=sum(d['vern_ok'] and d['solar365_12'] for d in c0),
                aut_solar12=sum(d['aut_ok'] and d['solar365_12'] for d in c0),
                vern_601=dict(Counter(d['vern_601_months'] for d in c0 if d['vern_ok'])),
                aut_601=dict(Counter(d['aut_601_months'] for d in c0 if d['aut_ok'])),
                min_gap_years=None)
            tab[key]['by500'] = dict(Counter(str((d['year'] - 1) // 500 * 500 if d['year'] < 0 else 0) for d in c0))
            tab[key]['dVern'] = sorted(d['dVern'] for d in c0) if conv == 'exclusive' else None
            ys = sorted(d['m1_dn'] for d in c0)
            if len(ys) > 1:
                gaps = [(b - a) / 365.25 for a, b in zip(ys, ys[1:])]
                tab[key]['min_gap_years'] = round(min(gaps), 1); tab[key]['max_gap_years'] = round(max(gaps), 1)
                tab[key]['median_gap_years'] = round(sorted(gaps)[len(gaps) // 2], 1)
    summ['table'] = tab
    # general month-length stats & sensitivity of single month starts to shifts
    sens = {}
    for model, (col, add) in MODELS.items():
        for lo, hi, name in ((START_DN, CUT_YEAR_DN, 'pre'), (CUT_YEAR_DN, END_DN, 'post')):
            idx = [i for i, r in enumerate(luns[0]) if lo <= r[col] < hi]
            for s in (1, -1, 2, -2, 4, -4):
                ch = sum(1 for i in idx if luns[s][i][col] != luns[0][i][col])
                sens[f'{model}|{name}|{s}'] = round(100 * ch / len(idx), 1)
        S = starts(luns[0], model)
        L = Counter(S[i + 1] - S[i] for i in range(len(S) - 1)); sens[f'{model}|lengths'] = dict(L)
        F = Counter(S[i + 5] - S[i] for i in range(len(S) - 5)); sens[f'{model}|five'] = dict(F)
    summ['sens'] = sens
    json.dump(summ, open('data/summary.json', 'w'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(tab, ensure_ascii=False, indent=0, default=str)[:6000])
    print(json.dumps(sens, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main()
