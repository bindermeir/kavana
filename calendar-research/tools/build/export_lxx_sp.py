"""Export Samaritan Pentateuch (CACCHT TF 7.5.1) and LXX Rahlfs (MyBible CSV) to plain verse text in _work/.
Usage: python3 -I export_lxx_sp.py ROOT"""
import sys, os, re, csv
ROOT = sys.argv[1]; D = f'{ROOT}/_downloads'; OUT = f'{ROOT}/_work'
# --- Samaritan Pentateuch ---
from tf.fabric import Fabric
TF = Fabric(locations=f'{D}/sp/tf/7.5.1', silent='deep')
api = TF.load('g_cons_utf8 trailer var_ft_utf8 var_ft_type book chapter verse', silent='deep')
F, L, T = api.F, api.L, api.T
os.makedirs(f'{OUT}/sp', exist_ok=True)
books = {}
for v in F.otype.s('verse'):
    b, c, vs = T.sectionFromNode(v)
    words = L.d(v, otype='word')
    txt = T.text(v)
    txt = re.sub(r'\s+', ' ', txt).strip()
    var = [f'{F.g_cons_utf8.v(w)}→{F.var_ft_utf8.v(w)} ({F.var_ft_type.v(w)})' for w in words if F.var_ft_utf8.v(w) is not None]
    books.setdefault(b, []).append(f'{c}:{vs}\t{txt}' + (f'\t«מהדורת טל-פלורנטין: {"; ".join(var)}»' if var else ''))
for b, lines in books.items():
    open(f'{OUT}/sp/{b}.txt', 'w', encoding='utf8').write('\n'.join(lines) + '\n')
print('SP', {b: len(l) for b, l in books.items()})
# --- LXX Rahlfs ---
B = f'{D}/LXX-Rahlfs-1935/11_end-users_files/MyBible/Bibles'
names = {}
for fn in ('books_main.csv', 'books_alternate.csv'):
    for row in csv.reader(open(f'{B}/{fn}', encoding='utf8'), delimiter='\t'):
        names.setdefault(fn, {})[row[1]] = row[2]
os.makedirs(f'{OUT}/lxx', exist_ok=True)
for fn, bk in (('LXX_final_main.csv', 'books_main.csv'), ('LXX_final_alternate.csv', 'books_alternate.csv')):
    out = {}
    for line in open(f'{B}/{fn}', encoding='utf8'):
        p = line.rstrip('\n').split('\t')
        if len(p) < 4: continue
        t = re.sub(r'<S>.*?</S>|<m>.*?</m>', '', p[3]); t = re.sub(r'<[^>]+>', '', t); t = re.sub(r'\s+', ' ', t).strip()
        out.setdefault(names[bk][p[0]], []).append(f'{p[1]}:{p[2]}\t{t}')
    for b, lines in out.items():
        open(f'{OUT}/lxx/{b}.txt', 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    print(fn, len(out))
