"""4Q320 f4iii-vi lists seven feasts over six years, each as weekday + serving course. On the 364-day frame with the 24-course rota,
weekday + course points to at most 3 dates a year. Intersect the six years: which date of the year does each feast have?  Only visible text is used."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_courses import C, info, date, L
ROOT = sys.argv[1]
KEY = {'ייריב':0,'ידע':1,'יד':1,'חרים':2,'שערים':3,'מלכי':4,'מימן':5,'מימ':5,'קוץ':6,'אביה':7,'ישוע':8,'שכני':9,'אלישיב':10,'יקים':11,'יק':11,'חפא':12,'ישבאב':13,'באב':13,'בלג':14,'אמר':15,'מר':15,'חזיר':16,'פצצ':17,'פתחיה':18,'יחזקא':19,'יכין':20,'ין':20,'גמול':21,'דליה':22,'מעוז':23,'מעז':23}
F = [('פסח','הפס'),('הנפת העומר','הנף'),('פסח שני','שני'),('שבועות','בועים'),('יום הזכרון','זכר'),('כפורים','כפ'),('סכות','סכ')]
rows = [l.rstrip('\n').split('\t') for l in open(f'{ROOT}/sandbox/stage-11/corpus/layer-8/qumran/4Q320.txt', encoding='utf8') if re.match(r'f4(iii|iv|v|vi):', l)]
year = 0; k = 0; cand = {f: None for f, _ in F}; log = []
for ref, t in rows:
    if 'מועדי' in t: year += 1; k = 0; continue
    if ref == 'f4iii:8' or len(t.replace('׃','').strip()) < 4: continue                      # line with the date of Yom Kippur, blank lines
    f = F[k][0]; k += 1
    v = re.sub(r'\[[^\]]*\]', '□', t); body = re.split('הפס|הנף|חג|יום', v)[0]
    nums = [int(x) for x in re.findall(r'\{(\d+)\}', body)]; full = re.findall(r'\{(\d+)\}', t.split('ב׳ו')[0])
    w = nums[0] if len(nums) == 1 and len(full) == 1 else None                                # numeral wholly visible
    s = re.sub(r'\{\d+\}|□|בשבת|בני', ' ', body); c = next((n for kk, n in sorted(KEY.items(), key=lambda x: -len(x[0])) if len(kk) > 2 and kk in s), None)
    if w is None and c is None: log.append((year, f, v, 'אין נתון נראה')); continue
    S = set()
    for n in range(364):
        y, m, d = date((year - 1) * 364 + n); ww, cc = info(year, m, d)
        if (w is None or ww == w) and (c is None or cc == C[c]): S.add((m, d))
    cand[f] = S if cand[f] is None else cand[f] & S
    log.append((year, f, v, f'יום {w or "?"}, משמרת {C[c] if c is not None else "?"}: {len(S)} תאריכים אפשריים'))
for x in log: print(*x, sep=' | ')
print()
for f in cand: print(f, '->', ', '.join(f'{d}/{m}' for m, d in sorted(cand[f])) or 'אין')
