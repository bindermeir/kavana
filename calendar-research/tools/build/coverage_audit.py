"""Coverage audit: which corpus lines contain time vocabulary but are never quoted in any research output?
A line counts as covered if any 3 consecutive words of it (2 for short Qumran lines; 5 for English) appear in the concatenated outputs.
Usage: coverage_audit.py ROOT OUTDIR"""
import sys, re, os, glob
ROOT, OUT = sys.argv[1], sys.argv[2]; C = ROOT + '/sandbox/stage-11/corpus/'
outs = [p for p in glob.glob(ROOT + '/sandbox/stage-*/output/*.md') + glob.glob(ROOT + '/results/**/*.md', recursive=True) if 'TG-' not in p and 'previous-' not in p]
def nh(s): return re.sub(r'\s+', ' ', re.sub(r'[^\u05d0-\u05ea ]', ' ', re.sub(r'[\[\]׳]', '', s))).strip()
def ne(s): return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', s.lower())).strip()
blob_h = ' ' + ' '.join(nh(open(p, encoding='utf8').read()) for p in outs) + ' '
blob_e = ' ' + ' '.join(ne(open(p, encoding='utf8').read()) for p in outs) + ' '
def covered(t, heb=True, k=3):
    w = (nh(t) if heb else ne(t)).split(); blob = blob_h if heb else blob_e
    if len(w) < k: return (' ' + ' '.join(w) + ' ') in blob if w else True
    return any((' ' + ' '.join(w[i:i + k]) + ' ') in blob for i in range(len(w) - k + 1))
NUM = r'(אחד|שנים|שלשה|שלושה|ארבעה|חמשה|ששה|שבעה|שמנה|שמונה|תשעה|עשור|עשרה|עשר|עשרים|שלשים|שלושים)'
HEB = re.compile(r'(?<![א-ת])(ה|ב|ל|מ|ו|וב|ול|כ|וה|מה|בה|לה)?(חדש|חדשים|חדשי|חדשיו|חדשיכם|ירח|ירחים|ירחי|שבת|שבתות|שבתת|שבתון|שבתו|שבתי|שבתתי|מועד|מועדים|מועדי|מועדיו|מועדיכם|מעד|חג|חגים|חגי|חגיכם|תקופת|תקופה|תקופות|תקפות|תקופתו|יובל|יבל|יובלים|שמטה|שבוע|שבעות|שבועות|שבעת|שבועים|כסה|שמש|מאור|מאורות|מארת|כוכבים|כימה|כסיל|מזלות|מזרות|קיץ|חרף|אביב|בציר|קציר|אסיף|אסף|זמן|זמנים|עדן|עדנין|לילה|בקר|ערב|ערבים|צהרים|משמרת|משמרות|מחלקת|מחלקות|דוק|אות|אותות|גורל|גורלות|שנה תמימה|ימים ימימה|לתשובת|בצאת השנה|ראש השנה)(?![א-ת])')
DATE = re.compile(r'(ב|ל)' + NUM + r'.{0,25}(לחדש|בחדש|לחודש|בחודש|ב׳ו|בו(?![א-ת])|לירח)')
EX = re.compile(r'אהל מועד|אוהל מועד')
EN = re.compile(r'\b(month|months|moon|sun|sabbath|sabbaths|week|weeks|jubilee|jubilees|feast|feasts|festival|year|years|days?|season|seasons|portal|new moon|star|stars|sign|signs|evening|morning|night)\b', re.I)
rep = {}
def scan(path, heb, kind):
    rows = []
    for l in open(path, encoding='utf8'):
        if l.startswith('#') or '\t' not in l: continue
        r, t = l.rstrip('\n').split('\t', 1); t0 = re.sub(r'\{[פס]\}', '', t)
        if heb:
            tt = EX.sub('', re.sub(r'[\[\]]', '', t0)); hit = HEB.search(tt) or DATE.search(tt)
            if kind == 'q' and len(nh(t0).split()) < 2: continue
        else: hit = EN.search(t0)
        if not hit: continue
        rows.append((r, t0, covered(t0, heb, 3 if heb else 5)))
    return rows
tot = {}
for L in range(1, 9):
    for p in sorted(glob.glob(C + f'layer-{L}/*.txt')):
        b = os.path.basename(p)[:-4]; heb = not b.startswith(('1Enoch', 'Jubilees')); rows = scan(p, heb, 'b')
        tot[(L, b)] = (len(rows), sum(not c for _, _, c in rows)); rep[(L, b)] = [(r, t) for r, t, c in rows if not c]
    for p in sorted(glob.glob(C + f'layer-{L}/qumran/*.txt')):
        b = 'Q:' + os.path.basename(p)[:-4]; rows = scan(p, True, 'q')
        if rows: tot[(L, b)] = (len(rows), sum(not c for _, _, c in rows)); rep[(L, b)] = [(r, t) for r, t, c in rows if not c]
os.makedirs(OUT, exist_ok=True)
with open(OUT + '/coverage_summary.tsv', 'w', encoding='utf8') as f:
    f.write('שכבה\tקובץ\tשורות עם מילות זמן\tמהן לא צוטטו\n')
    for (L, b), (n, u) in sorted(tot.items()): f.write(f'{L}\t{b}\t{n}\t{u}\n')
for (L, b), rows in rep.items():
    if not rows: continue
    d = f'{OUT}/layer-{L}'; os.makedirs(d, exist_ok=True)
    open(f'{d}/{b.replace("Q:", "Q_")}.txt', 'w', encoding='utf8').write('\n'.join(f'{r}\t{t}' for r, t in rows) + '\n')
import collections; agg = collections.Counter(); un = collections.Counter()
for (L, b), (n, u) in tot.items(): k = (L, 'קומראן' if b.startswith('Q:') else 'ספרים'); agg[k] += n; un[k] += u
for k in sorted(agg): print(k, agg[k], 'לא צוטטו', un[k])
