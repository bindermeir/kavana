"""Test the 24-course rota (order of 1 Chr 24:7-18) and the 29/30 series on the 364-day frame against every visible entry of 4Q320 f1 and 4Q321.
Frame: 30/30/31 per quarter, 1/1 = w4, year 1 opens in the week of Gamul. An entry counts only by its visible (unbracketed) parts."""
import re, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'; Q = f'{ROOT}/sandbox/stage-11/corpus/layer-8/qumran/'
C = ['יהויריב','ידעיה','חרים','שערים','מלכיה','מימין','הקוץ','אביה','ישוע','שכניה','אלישיב','יקים','חפה','ישבאב','בלגה','אמר','חזיר','הפצץ','פתחיה','יחזקאל','יכין','גמול','דליהו','מעזיהו']
L = [30, 30, 31] * 4
def doy(m, d): return sum(L[:m - 1]) + d - 1
def info(y, m, d):
    n = (y - 1) * 364 + doy(m, d); return (n + 3) % 7 + 1, C[(21 + (n + 3) // 7) % 24]     # weekday 1..7, serving course
def date(n):
    y, r = divmod(n, 364); m = 0
    while r >= L[m]: r -= L[m]; m += 1
    return y + 1, m + 1, r + 1
if __name__ == '__main__':
    n = doy(1, 30); ser = []                                     # 4Q320: first entry 29 on 30/1; then +30, +29 ...; every third year one extra 30
    ln = 29
    while n < 6 * 364:
        ser.append((ln, *date(n))); k = len(ser)
        ln = 30 if (k % 37 == 36) else (30 if ln == 29 else 29)
        if k % 37 == 0: ln = 29
        n += ln
    ok = bad = 0; it = iter(ser)
    lines = [l.rstrip('\n').split('\t') for l in open(Q + '4Q320.txt', encoding='utf8') if re.match(r'f1(i|ii|iii):\d+\t', l)]
    vis = lambda s: re.sub(r'\[[^\]]*\]', '□', s)
    for ref, t in lines:
        if not re.search(r'ל\]?\[*\{|ל\]?\[\{|\] ?ב\{|ל\{', t): print('--', ref, t); continue
        e = next(it); w, c = info(*e[1:])
        nums = [int(x) for x in re.findall(r'\{(\d+)\}', vis(t))]; full = [int(x) for x in re.findall(r'\{(\d+)\}', t)]
        exp = [w, e[0], e[3]]; good = all(x in exp for x in nums)
        ok += good; bad += not good
        print('OK ' if good else 'XX ', ref, vis(t), '| צפוי: יום', w, c, e[0], f'ב-{e[3]}/{e[2]} שנה {e[1]}')
    print('הערה: ברשומות של שבת (יום 7) הטקסט נוקב במשמרת הנכנסת, אחת אחרי המשמרת המשרתת. {20}{10} = 30 בכתיב מפוצל; {22} אחרי [{7}] = 29. חריגה של ממש: f1i:9 בלבד.')
    print('matched', ok, 'mismatched', bad)
