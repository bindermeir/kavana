"""Exhaustive test: which month-length patterns fit the visible date+weekday pairs?  w1 = first day of week ... w7 = sabbath.
Assumes only: a continuous 7-day week, the same pattern every year, 12 months, all manuscripts share one scheme."""
CORE = {  # month number, day and weekday all written (small restorations noted in calendar-v11 section 3)
 '4Q400 f1i:1': (1, 4, 7), '4Q321 3:8': (2, 30, 7), '4Q252 1:4': (2, 17, 1), '4Q252 1:6-7': (3, 26, 5), '4Q321 4:2': (7, 5, 1),
 '4Q252 1:8': (7, 14, 3), '4Q252 1:9-10': (7, 17, 6), '4Q321 4:3': (8, 5, 3), '4Q321 3:5': (9, 4, 4), '4Q324a f1ii:3': (10, 1, 4),
 '4Q321 3:6': (11, 2, 7), '4Q252 1:13-14': (11, 10, 1), '4Q321 1:4': (11, 22, 6), '4Q321 1:5': (12, 22, 1)}
IMPL = {'4Q325 f1:1': (1, 18, 7), '4Q325 f1:2': (1, 25, 7), '4Q325 f1:4': (2, 2, 7), '4Q325 f1:7': (3, 1, 1)}   # month implied by the sequence of the text
SEQ = {'4Q320 f1ii:8': (4, 18, 7), '4Q325 f2:2': (5, 9, 7), '4Q325 f2:3': (5, 23, 7), '4Q321 4:1': (6, 7, 7)}   # month partly visible (4Q320) or fixed by the next entry
YEAR1 = {'4Q320 f1ii:1': (10, 23, 5), '4Q320 f1ii:2': (11, 22, 6), '4Q320 f1ii:3': (12, 22, 1)}
YEAR2 = {'4Q320 f1ii:5': (1, 20, 2), '4Q320 f1ii:6': (2, 20, 4)}                                                     # "the second year": weekday of year 2, no assumption of repetition
M394 = {'4Q394 iii': (4, 25, 7), '4Q394 iii ': (5, 2, 7), '4Q394 v': (6, 22, 1)}                                   # months 4 and 6 fully restored by the editor
Q320 = {'4Q320 זכרון': (7, 1, 4), '4Q320 סכות': (7, 15, 4), '4Q320 פסח': (1, 14, 3)}                                 # weekday here, date from Lev 23
def run(name, pairs, L, wrap=True, year2=None):
    by = {}
    for a, d, w in pairs.values(): by.setdefault(a, []).append((d, w))
    sol = []
    def go(w1, k, st, m):                     # month by month; a branch is dropped as soon as a pair fails
        if k == 12:
            if wrap and sum(m) % 7: return    # 4Q252 2:1-3: 17/2 is again w1 a year later
            if year2 and not all((w1 - 1 + sum(m) + sum(m[:a - 1]) + d - 1) % 7 + 1 == w for a, d, w in year2.values()): return
            sol.append((w1, m)); return
        if any((st + d - 1) % 7 + 1 != w for d, w in by.get(k + 1, ())): return
        for x in L: go(w1, k + 1, (st + x) % 7, m + (x,))
    for w1 in range(1, 8): go(w1, 0, w1 - 1, ())
    print(f'{name}: {len(sol)} פתרונות; סכומים {sorted({sum(m) for _, m in sol})}; 1/1 ביום {sorted({w for w, _ in sol})}')
    for i in range(12): print(f'  חודש {i+1}:', sorted({m[i] for _, m in sol}), end='')
    print()
    return sol
R = (29, 30, 31)
run('א. ליבה (14 צמדים), אורכים 29-31, 17/2 חוזר ביום ראשון', CORE, R)
run('ב. ליבה, בלי הנחת חזרה', CORE, R, wrap=False)
run('ג. ליבה + שנה שנייה כתובה (4Q320), בלי הנחת חזרה', {**CORE, **YEAR1}, R, wrap=False, year2=YEAR2)
run('ד. כמו ג + צמדים שחודשם חלקי או נובע מסדר הרשומות', {**CORE, **YEAR1, **IMPL, **SEQ}, R, wrap=False, year2=YEAR2)
run('ה. כמו ד + ימי המועדים (4Q320, תאריכים מויקרא כג) + 4Q394', {**CORE, **YEAR1, **IMPL, **SEQ, **Q320, **M394}, R, wrap=False, year2=YEAR2)
run('ו. 4Q320 + 4Q321 בלבד (בלי 4Q252)', {k: v for k, v in {**CORE, **YEAR1, **SEQ}.items() if k.startswith(('4Q320', '4Q321'))}, R, wrap=False, year2=YEAR2)
run('ז. 4Q252 בלבד', {k: v for k, v in CORE.items() if k.startswith('4Q252')}, R)
run('ח. ליבה, רק חודשים של 29/30', CORE, (29, 30), wrap=False)
run('ט. ליבה, כל חודש 30', CORE, (30,), wrap=False)
