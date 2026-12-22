"""Out-of-sample test: under the 364-day grid (30/30/31, 1/1 = Wednesday, fixed by Qumran texts), on which weekday do the dated events of the
Hebrew Bible fall?  If biblical dates were unrelated to that grid, about 1/7 of the journeys, labours and battles would fall on a Sabbath.
Input: sandbox/stage-11/output/dated-events.tsv (classified by a reader who did not compute weekdays). Usage: sabbath_test.py ROOT"""
import sys, os, math, collections as C; sys.dont_write_bytecode = True
ROOT = sys.argv[1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_courses import L, doy
MN = {'ניסן': 1, 'זו': 2, 'זיו': 2, 'סיון': 3, 'אלול': 6, 'האתנים': 7, 'אתנים': 7, 'בול': 8, 'כסלו': 9, 'טבת': 10, 'שבט': 11, 'אדר': 12, 'האביב': 1, 'אביב': 1}
W = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שבת']
rows = []
for i, l in enumerate(open(f'{ROOT}/sandbox/stage-11/output/dated-events.tsv', encoding='utf8')):
    p = l.rstrip('\n').split('\t')
    if i == 0 or len(p) < 8: continue
    m = p[2].strip(); m = int(m) if m.isdigit() else next((v for k, v in MN.items() if k in m), None)
    d = ''.join(ch for ch in p[3] if ch.isdigit())
    if not m or not d or not (1 <= int(d) <= L[m - 1] + 1): print('  דילוג:', p[:4]); continue
    rows.append(dict(f=p[0], r=p[1], m=m, d=int(d), q=p[5], act=p[6], t=p[7].strip(), note=p[8] if len(p) > 8 else ''))
wd = lambda m, d, s: (doy(m, d) + s) % 7                       # s = weekday index of 1/1 (0 = Sunday ... 3 = Wednesday)
WORK = ('מסע', 'מלאכה', 'מלחמה')
seen = set(); uniq = []
for r in rows:                                                  # the same event dated in parallel books counts once
    k = (r['m'], r['d'], r['t'], r['act'][:12])
    if k in seen: continue
    seen.add(k); uniq.append(r)
print(f'אירועים מתוארכים: {len(rows)}; אחרי איחוד כפילויות: {len(uniq)}')
print('לפי סוג:', dict(C.Counter(r['t'] for r in uniq)))
def binom_le(k, n, p=1 / 7): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
for label, sel in (('מסע, מלאכה ומלחמה', [r for r in uniq if r['t'] in WORK]), ('מסע בלבד', [r for r in uniq if r['t'] == 'מסע']), ('פולחן, דיבור ואחר (קבוצת ביקורת)', [r for r in uniq if r['t'] not in WORK])):
    n = len(sel); print(f'\n== {label}: {n} אירועים. צפוי בשבת במקרה: {n / 7:.1f}')
    for s in range(7):
        hits = [r for r in sel if wd(r['m'], r['d'], s) == 6]
        print(f'  אם 1/1 ביום {W[s]}: {len(hits)} בשבת' + ('   <== הלוח של קומראן' if s == 3 else '') + (f'  (הסתברות ל-{len(hits)} או פחות במקרה: {binom_le(len(hits), n):.3f})' if s == 3 else ''))
    dist = C.Counter(W[wd(r['m'], r['d'], 3)] for r in sel); print('  פיזור לפי יום בשבוע בלוח קומראן:', {w: dist.get(w, 0) for w in W})
print('\n== האירועים שחלים בשבת בלוח קומראן (1/1 = רביעי):')
for r in uniq:
    if wd(r['m'], r['d'], 3) == 6: print(f"  {r['d']}/{r['m']} {r['f']} {r['r']} [{r['t']}] {r['act'][:70]} {('| ' + r['note'][:60]) if r['note'] else ''}")
print('\n== מסעות, מלאכות ומלחמות: היום בשבוע בלוח קומראן')
for r in sorted((r for r in uniq if r['t'] in WORK), key=lambda r: (r['m'], r['d'])): print(f"  {r['d']}/{r['m']} {W[wd(r['m'], r['d'], 3)]}\t{r['f']} {r['r']}\t[{r['t']}] {r['act'][:60]}")
print('\n== לפי קבוצת ספרים (מסע, מלאכה ומלחמה): מספר האירועים בשבת בכל אחת משבע האפשרויות ליום של 1/1 (ראשון ... שבת)')
G = {'מלכים, ירמיהו, יהושע (שכבה 3)': 'layer-3', 'התורה הכוהנית ויחזקאל (שכבה 4)': 'layer-4', 'עזרא, נחמיה, חגי, דה"ב (שכבה 5)': 'layer-5', 'אסתר (שכבה 6)': 'layer-6', 'הכול בלי אסתר': None}
for g, pre in G.items():
    sel = [r for r in uniq if r['t'] in WORK and (r['f'].startswith(pre) if pre else not r['f'].startswith('layer-6'))]
    cnt = [sum(wd(r['m'], r['d'], s) == 6 for r in sel) for s in range(7)]
    print(f'  {g}: {len(sel)} אירועים; בשבת לפי יום פתיחה: {cnt}; בלוח קומראן (רביעי): {cnt[3]}; צפוי במקרה {len(sel) / 7:.1f}; הסתברות {binom_le(cnt[3], len(sel)):.2f}')
days = C.Counter(r['d'] for r in uniq); print('\n== באילו ימים בחודש חלים האירועים המתוארכים:', dict(sorted(days.items())))
