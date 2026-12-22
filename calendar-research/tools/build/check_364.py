"""Exhaustive test: which month-length patterns fit the visible date+weekday pairs?  w1 = first day of week ... w7 = sabbath.
Assumes only: a continuous 7-day week, the same pattern every year, 12 months, all manuscripts share one scheme."""
from itertools import product
CORE = {  # month number, day and weekday all written (small restorations noted in calendar-v11 section 3)
 '4Q400 f1i:1': (1, 4, 7), '4Q321 3:8': (2, 30, 7), '4Q252 1:4': (2, 17, 1), '4Q252 1:6-7': (3, 26, 5), '4Q321 4:2': (7, 5, 1),
 '4Q252 1:8': (7, 14, 3), '4Q252 1:9-10': (7, 17, 6), '4Q321 4:3': (8, 5, 3), '4Q321 3:5': (9, 4, 4), '4Q324a f1ii:3': (10, 1, 4),
 '4Q321 3:6': (11, 2, 7), '4Q252 1:13-14': (11, 10, 1), '4Q321 1:4': (11, 22, 6), '4Q321 1:5': (12, 22, 1)}
IMPL = {'4Q325 f1:1': (1, 18, 7), '4Q325 f1:2': (1, 25, 7), '4Q325 f1:4': (2, 2, 7), '4Q325 f1:7': (3, 1, 1)}   # month implied by the sequence of the text
M394 = {'4Q394 iii': (4, 25, 7), '4Q394 iii ': (5, 2, 7), '4Q394 v': (6, 22, 1)}                                   # month from the editor's arrangement
Q320 = {'4Q320 זכרון': (7, 1, 4), '4Q320 סכות': (7, 15, 4), '4Q320 פסח': (1, 14, 3)}                                 # weekday here, date from Lev 23
def run(name, pairs, L, wrap=True, years=(1,)):
    sol = []
    P = list(pairs.values())
    for w1 in range(1, 8):
        for m in product(L, repeat=12):
            if wrap and sum(m) % 7: continue          # 4Q252 2:1-3: 17/2 is again w1 a year later
            st = [w1 - 1]
            for x in m[:-1]: st.append((st[-1] + x) % 7)
            if all((st[a - 1] + d - 1) % 7 + 1 == w for a, d, w in P): sol.append((w1, m))
    print(f'{name}: {len(sol)} פתרונות; סכומים {sorted({sum(m) for _, m in sol})}; 1/1 ביום {sorted({w for w, _ in sol})}')
    for i in range(12): print(f'  חודש {i+1}:', sorted({m[i] for _, m in sol}), end='')
    print()
    return sol
run('א. ליבה, אורכים 29-31', CORE, (29, 30, 31))
run('ב. ליבה + 4Q325', {**CORE, **IMPL}, (29, 30, 31))
run('ג. ליבה + 4Q325 + ימי המועדים (4Q320, תאריכים מויקרא כג)', {**CORE, **IMPL, **Q320}, (29, 30, 31))
run('ד. הכול, כולל 4Q394', {**CORE, **IMPL, **Q320, **M394}, (29, 30, 31))
run('ה. ליבה בלי הנחת המחזור השנתי', CORE, (29, 30, 31), wrap=False)
run('ו. ליבה, רק חודשים של 29/30', CORE, (29, 30), wrap=False)
run('ז. ליבה, כל חודש 30', CORE, (30,), wrap=False)
