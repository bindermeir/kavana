"""Re-examination checks (all arithmetic shown). Usage: python3 -B reexam_checks.py ROOT"""
import sys, os, itertools, collections as C; sys.dont_write_bytecode = True
ROOT = sys.argv[1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_courses import L, doy, date, info
W = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שבת']
print('== 1. יחזקאל: מ-5/4 בשנה 5 (א:א-ב) עד 5/6 בשנה 6 (ח:א); ביניהם 7 ימים (ג:טו) + 390 + 40 ימי שכיבה (ד:ה-ו) = 437')
need = 7 + 390 + 40
for name, yr, mo in (('שנה של 364, חודשים 30/30/31', 364, [30, 30]), ('12 חודשי ירח (354), חודשים 29/30', 354, [29, 30]), ('12 חודשי ירח (355), חודשים 30/30', 355, [30, 30]),
                     ('13 חודשי ירח (384), חודשים 29/30', 384, [30, 29]), ('שנה של 360, חודשים של 30', 360, [30, 30]), ('שנה של 365', 365, [30, 31])):
    have = yr + sum(mo); print(f'  {name}: {yr} + {sum(mo)} = {have} ימים; נדרשים {need}; ' + ('מספיק' if have >= need else f'חסרים {need - have}'))
print('  בשבעים: 190 במקום 390 (150 + 40), ו-ח:א בחודש החמישי: נדרשים 7 + 190 = 197 (או 237 אם ה-40 נוספים), ויש 364 + 30 = 394 או 354 + 29 = 383: מספיק בכל לוח')
print('== 2. 11Q5 27:7-8: 30 שירים "לקורבן ראשי החודשים ולכול ימי המועדות וליום הכפורים"')
F = dict(ראשי_חודשים_12=12, ראשי_חודשים_13=13, פסח=1, מצות_7=7, מצות_ראשון_ושביעי=2, עומר=1, שבועות=1, יין=1, שמן=1, עצים_6=6, תרועה=1, סוכות_7=7, סוכות_ראשון=1, עצרת=1)
sols = []
for k in range(1, len(F) + 1):
    for c in itertools.combinations(F, k):
        if sum(F[x] for x in c) + 1 != 30: continue                      # +1 = יום הכפורים, נמנה בנפרד בטקסט
        if ('ראשי_חודשים_12' in c) == ('ראשי_חודשים_13' in c): continue
        if 'מצות_7' in c and 'מצות_ראשון_ושביעי' in c or 'סוכות_7' in c and 'סוכות_ראשון' in c: continue
        if not ({'מצות_7', 'מצות_ראשון_ושביעי'} & set(c)) or not ({'סוכות_7', 'סוכות_ראשון'} & set(c)) or 'שבועות' not in c: continue   # שלושת הרגלים חייבים להיות
        sols.append(c)
print(f'  צירופים שנותנים 30 (עם שלושת הרגלים): {len(sols)}')
for c in sols: print('   ', ' + '.join(f'{x}' for x in c), '+ כפורים')
print('  רשימת המוספים של במדבר כח-כט: 12 ראשי חודשים + 7 מצות + 1 בכורים + 1 תרועה + 1 כפורים + 7 סכות + 1 עצרת =', 12 + 7 + 1 + 1 + 1 + 7 + 1)
print('== 3. 4Q317 f1+1aii מול 4Q321: חודש שבו 8 בחודש ביום ראשון ("באחד לשבת"), האור כלה להיכסות ב-8, ונגלה כולו ב-22')
n = doy(1, 30); ln = 29; X = [0]; k = 0
while n < 3 * 364: X.append(n); k += 1; ln = 30 if k % 37 == 36 else (30 if ln == 29 else 29); n += ln
X.append(3 * 364)
for y in (1, 2, 3):
    for m in range(1, 13):
        if info(y, m, 8)[0] != 1: continue
        d8, d22 = (y - 1) * 364 + doy(m, 8), (y - 1) * 364 + doy(m, 22)
        near = [(x - d8, x - d22) for x in X if abs(x - d8) <= 2 or abs(x - d22) <= 2]
        if near: print(f'  שנה {y} חודש {m}: נקודת הסדרה (X) חלה {["%+d ימים מה-8" % a if abs(a) <= 2 else "%+d ימים מה-22" % b for a, b in near]}; דוק = X + 16/17 או X הבא - 13:', [date(x - 13)[1:] for x in X if 0 < x - d8 <= 31][:1], [date(x + 16)[1:] for x in X if -2 <= x - d8 <= 2])
print('== 4. שמיים: כמה לילות מערב הראייה הראשונה עד ליל המילוא, ומליל המילוא עד ערב הראייה הבא (13,235 חודשים)')
def jd(s):
    d, _, t = s.partition(' '); neg = d.startswith('-'); y, m, dd = map(int, d.lstrip('-').split('/')); y = 1 - y if neg else y
    h, mi = map(int, t.split(':')) if t else (18, 0); a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    return dd + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083 - 0.5 + (h + mi / 60) / 24
rows = [l.rstrip('\n').split('\t') for l in open(f'{ROOT}/_work/astronomy/lunations_jerusalem.tsv', encoding='utf8')][1:]
night = lambda j: int(j - 0.25 + 0.5)                       # הלילה שמתחיל ב-18:00: מספר שלם לכל לילה
fv = [night(jd(r[8])) for r in rows]; fm = [night(jd(r[5]) - 0.25) for r in rows]   # ליל המילוא: הלילה שבו חל רגע המילוא (או שלפניו אם ביום)
lv = [night(jd(r[16] + ' 05:00')) for r in rows]
a = C.Counter(f - v for v, f in zip(fv, fm)); b = C.Counter(v - f for f, v in zip(fm, fv[1:])); c = C.Counter(l - f for f, l in zip(fm, lv[1:]))
pr = lambda t, cnt: print('  ' + t + ': ' + ', '.join(f'{k}: {100 * v / sum(cnt.values()):.0f}%' for k, v in sorted(cnt.items())))
pr('ראייה ראשונה -> מילוא (בסכמה, אם X = מילוא ודוק = סהר ראשון: 13 קבוע)', a); pr('מילוא -> ראייה ראשונה (בסכמה: 16 או 17)', b); pr('מילוא -> בוקר הראייה האחרונה של הסהר הישן', c)
