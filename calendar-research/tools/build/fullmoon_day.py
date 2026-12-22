"""Full count over lunations_jerusalem.tsv: on which day of a month that starts at first visibility does the full moon fall; month lengths and runs.
Day 1 starts at sunset (taken as 18:00 local mean time) of the evening of first visibility. Usage: fullmoon_day.py ASTRO_DIR"""
import sys, collections as C
A = sys.argv[1]
def jd(s):                                  # Julian calendar, no year 0
    d, _, t = s.partition(' '); neg = d.startswith('-'); y, m, dd = map(int, d.lstrip('-').split('/'))
    if neg: y = 1 - y
    h, mi = map(int, t.split(':')) if t else (18, 0)
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return dd + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083 - 0.5 + (h + mi / 60) / 24
rows = [l.rstrip('\n').split('\t') for l in open(f'{A}/lunations_jerusalem.tsv', encoding='utf8')][1:]
assert max(abs(jd(r[2]) - 35.24 / 360 - float(r[4])) for r in rows) < 0.01, 'calendar conversion'
out = []; p = lambda *x: out.append('\t'.join(map(str, x)))
p('# ספירה מלאה של', len(rows), 'חודשים, 1000 לפנה"ס עד 70 לספירה. יום 1 מתחיל בשקיעה (18:00) של ערב הראייה הראשונה. השוואה בלבד: אף טקסט בקורפוס אינו קובע שכך מתחיל חודש.')
for name, col in (('B+ (ראייה בתנאים טובים)', 8), ('C+ (ראייה בתנאים מעולים)', 12)):
    ev = [jd(r[col]) for r in rows]; fm = C.Counter(int(jd(r[5]) - e) + 1 for r, e in zip(rows, ev))
    p(f'## מוסכמה: {name}'); p('היום בחודש שבו חל רגע המילוא', 'מספר חודשים', 'אחוז')
    for k in sorted(fm): p(k, fm[k], f'{100*fm[k]/len(rows):.2f}')
    L = [round(b - a) for a, b in zip(ev, ev[1:])]; ln = C.Counter(L)
    p('אורך החודש בימים', 'מספר חודשים', 'אחוז')
    for k in sorted(ln): p(k, ln[k], f'{100*ln[k]/len(L):.2f}')
    run = C.Counter(); n = 1
    for a, b in zip(L, L[1:] + [None]):
        if a == b: n += 1
        else: run[(a, n)] += 1; n = 1
    p('רצף של חודשים באותו אורך', 'אורך הרצף', 'מספר מקרים')
    for (a, n), c in sorted(run.items()): p(a, n, c)
    for k in (2, 3, 6, 12): 
        s = C.Counter(sum(L[i:i+k]) for i in range(len(L) - k + 1)); p(f'סכום {k} חודשים רצופים', *(f'{d}: {c}' for d, c in sorted(s.items())))
open(f'{A}/fullmoon_day_and_month_length.tsv', 'w', encoding='utf8').write('\n'.join(out) + '\n'); print('\n'.join(out))
