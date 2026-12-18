"""Stage 11 sources -> plain verse text in _work/: Targums (ETCBC/targum TF 0.1), Peshitta (ETCBC/peshitta plain 0.2),
Hebrew Ben Sira (word tables of metz-theolab, reassembled per manuscript and verse). Usage: python3 -I export_stage11.py ROOT"""
import sys, os, re, csv, glob
ROOT = sys.argv[1]; D = f'{ROOT}/_downloads'; OUT = f'{ROOT}/_work'
# --- Targums ---
from tf.fabric import Fabric
TF = Fabric(locations=f'{D}/targum/tf/0.1', silent='deep')
api = TF.load('book chapter verse text cons_utf8 trailer', silent='deep')
F, L, T = api.F, api.L, api.T
os.makedirs(f'{OUT}/targum', exist_ok=True)
for t in F.otype.s('text'):
    name = F.text.v(t)
    for b in L.d(t, otype='book'):
        lines = []
        for v in L.d(b, otype='verse'):
            txt = re.sub(r'\s+', ' ', T.text(v, fmt='text-cons')).strip()
            if txt: sec = T.sectionFromNode(v); lines.append(f'{sec[1]}:{sec[2]}\t{txt}')
        if lines:
            open(f'{OUT}/targum/{name}__{F.book.v(b)}.txt', 'w', encoding='utf8').write('\n'.join(lines) + '\n')
print('targum files', len(os.listdir(f'{OUT}/targum')))
# --- Peshitta ---
os.makedirs(f'{OUT}/peshitta', exist_ok=True)
for p in sorted(glob.glob(f'{D}/peshitta/plain/0.2/*.txt')):
    ch, cur, out = None, None, []
    for ln in open(p, encoding='utf8'):
        ln = ln.rstrip('\n')
        m = re.match(r'^Chapter (\d+)', ln)
        if m: ch = m.group(1); continue
        m = re.match(r'^(\d+) (.*)$', ln)
        if m and ch:
            if cur: out.append(cur)
            cur = f'{ch}:{m.group(1)}\t{m.group(2).strip()}'
        elif ln.strip() and cur: cur += ' ' + ln.strip()
    if cur: out.append(cur)
    open(f'{OUT}/peshitta/{os.path.basename(p)}', 'w', encoding='utf8').write('\n'.join(out) + '\n')
print('peshitta files', len(os.listdir(f'{OUT}/peshitta')))
# --- Hebrew Ben Sira ---
fixed = []; lastv = 0
per = {}   # ms -> list of (wordcount, {verse_label: text}, chapters)
for p in sorted(glob.glob(f'{D}/bensira-metz/data/MSS_*.csv')):
    rows = [{k.strip(): v for k, v in r.items() if k} for r in csv.DictReader(open(p, encoding='utf-8-sig'))]
    mss = [k[3:] for k in rows[0].keys() if k.startswith('MS_')]
    ch = vs = None; acc = {m: {} for m in mss}; cnt = {m: 0 for m in mss}; chs = {m: set() for m in mss}
    for r in rows:
        if r['Chapter'].strip(): ch = r['Chapter'].strip(); lastv = 0
        if r['Verse'].strip():
            vs = r['Verse'].strip()
            mv = re.match(r'(\d+)', vs)
            if mv and '/' not in vs and ':' not in vs:
                # a verse number that falls back without a chapter mark means the table moved to the next chapter
                if int(mv.group(1)) < lastv - 2 and ch and ch.isdigit(): ch = str(int(ch) + 1); fixed.append((os.path.basename(p), ch))
                lastv = int(mv.group(1))
        key = vs if ('/' in (vs or '') or ':' in (vs or '')) else f'{ch}:{vs}'
        for m in mss:
            w = (r.get('MS_' + m) or '').strip()
            if w: acc[m].setdefault(key, []).append(w); cnt[m] += 1; chs[m].add(ch)
    for m in mss:
        if cnt[m]: per.setdefault(m, []).append((cnt[m], {k: ' '.join(v) for k, v in acc[m].items()}, chs[m]))
# one source table per chapter: the table with most words for that manuscript wins the chapters it covers
best = {}
for m, lst in per.items():
    taken = set(); best[m] = {}
    for c, d, chs in sorted(lst, key=lambda x: -x[0]):
        new = chs - taken
        for k, t in d.items():
            kc = re.findall(r'\d+', k.split('/')[0])
            kch = k.split(':')[0] if ':' in k and '/' not in k else None
            if kch is None or kch in new: best[m][k] = (0, t)
        taken |= chs
os.makedirs(f'{OUT}/bensira_heb', exist_ok=True)
def sk(k):
    n = re.findall(r'\d+', k); return (int(n[0]), int(n[1]) if len(n) > 1 else 0, k) if n else (999, 0, k)
for m, d in best.items():
    lines = [f'{k}\t{t}' for k, (i, t) in sorted(d.items(), key=lambda x: sk(x[0]))]
    open(f'{OUT}/bensira_heb/MS_{m}.txt', 'w', encoding='utf8').write('\n'.join(lines) + '\n')
print('chapter breaks inferred', fixed); print('bensira', {m: len(d) for m, d in best.items()})
