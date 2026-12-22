"""Check every quotation in data.py against the stage-11 corpus. Usage: python3 verify.py ROOT"""
import sys, re, unicodedata; sys.dont_write_bytecode = True
from data import SYS
C = sys.argv[1] + '/sandbox/stage-11/corpus/'
def norm(s): return re.sub(r'\s+', ' ', re.sub(r'[\[\]׃]', '', re.sub(r'\] ?\[', '', s))).strip()
n = bad = 0
for s in SYS:
    for x in s['par'] + s['fe']:
        for f, r, w in x['c']:
            n += 1; row = [l.rstrip('\n').split('\t', 1)[1] for l in open(C + f + '.txt', encoding='utf8') if re.match(re.escape(r) + r'[אב]?\t', l)]
            if not any(norm(w) in norm(t) for t in row): bad += 1; print('XX', s['id'], f, r, w, '|', [t[:120] for t in row])
            elif x['g'] == 'v':                                    # words claimed as visible: show what is inside brackets
                t = next(t for t in row if norm(w) in norm(t))
                if '[' in t and w not in t: print('..', s['id'], r, '| במקור:', t[:110])
print('quotations', n, 'failed', bad)
