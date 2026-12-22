"""Stage 12 sources -> plain text in _work/. Usage: python3 -I export_stage12.py ROOT
1. Hebrew Ben Sira, TEI files of metz-theolab/bensira-xml (Rey & Reymond 2024): one file per manuscript, [ ] = reconstructed by the editors.
2. Targums to Prophets and Writings, Sefaria export: consonantal + pointed."""
import sys, os, re, json, glob, shutil
import xml.etree.ElementTree as E
ROOT = sys.argv[1]; D = f'{ROOT}/_downloads'; OUT = f'{ROOT}/_work'
# ---------- Ben Sira ----------
def inner(e):
    """text of a word; reconstructed letters inside [ ], lacunae as [...]"""
    s = e.text or ''
    for c in e:
        if c.tag == 'g': s += '[' + inner(c) + ']'
        elif c.tag in ('space', 'blank'): s += '…'
        elif c.tag == 'del': s += '{{' + inner(c) + '}}'
        elif c.tag == 'stich': s += ' / '
        else: s += inner(c)
        s += c.tail or ''
    return s
def clean(s):
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\[\s*', '[', s); s = re.sub(r'\s*\]', ']', s)
    s = s.replace('[]', '[…]')
    return re.sub(r'\](\s?)\[', r'\1', s).strip()
warn = []
def words(node, ms, ch):
    parts, margins = [], []
    def walk(n):
        for e in n:
            if e.tag == 'w':
                t = re.sub(r'\s+', '', inner(e).replace(' / ', '\x01')).replace('\x01', ' / ')
                flag = next((v for k, v in e.attrib.items() if k.startswith('recon')), '0')
                if flag == '1' and '[' not in t and t: warn.append((ms, ch, n.get('n') or n.get('verse'), t))
                if t: parts.append(t)
            elif e.tag == 'stich': parts.append('/')
            elif e.tag == 'space': parts.append('[…]')
            elif e.tag == 'line': walk(e)
            elif e.tag == 'margin': margins.append(e)
            elif e.tag == 'div': pass
    walk(node); return clean(' '.join(parts)), margins
shutil.rmtree(f'{OUT}/bensira_tei', ignore_errors=True); os.makedirs(f'{OUT}/bensira_tei')
for p in sorted(glob.glob(f'{D}/bensira-xml/tei_files/*.xml')):
    ms = os.path.basename(p)[3:-4]; lines = []
    def emit(node, ch):
        for e in node:
            if e.tag == 'div' and e.get('type') == 'chap': emit(e, e.get('n'))
            elif e.tag == 'div':
                txt, mg = words(e, ms, ch); ln = next((x for x in e.iter('line')), None)
                loc = '' if ln is None else f'{ln.get("folio") or ln.get("col") or ""} שורה {ln.get("n")}'.strip()
                lines.append(f'{ch}:{e.get("n")}\t{txt}\t({loc})')
                for m in mg: margin(m, ch)
                emit([x for x in e if x.tag == 'div'], ch)
            elif e.tag == 'margin': margin(e, ch)
    def margin(m, ch):
        txt, _ = words(m, ms, ch)
        if txt: lines.append(f'{ch}:{m.get("verse")} שוליים\t{txt}\t({m.get("type")}, שורה {m.get("line")})')
        emit([x for x in m if x.tag == 'div'], ch)
    emit(E.parse(p).getroot().find('.//ms'), '?')
    open(f'{OUT}/bensira_tei/MS_{ms}.txt', 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    print(ms, len(lines))
print('flagged reconstructed without bracket:', len(warn), warn[:12])
# ---------- Targums ----------
PTS = re.compile('[\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7]')
shutil.rmtree(f'{OUT}/targum_np', ignore_errors=True); os.makedirs(f'{OUT}/targum_np')
for p in sorted(glob.glob(f'{D}/sefaria/targum/*.json')):
    j = json.load(open(p, encoding='utf8')); o = []; empty = 0
    for ci, ch in enumerate(j['text'], 1):
        for vi, v in enumerate(ch, 1):
            v = re.sub(r'<[^>]+>', '', v if isinstance(v, str) else ' '.join(v)); v = re.sub(r'\s+', ' ', v).strip()
            if v: o.append((f'{ci}:{vi}', v))
            else: empty += 1
    fn = os.path.basename(p)[:-5]
    json.dump({'title': j['title'], 'version': j['versionTitle'], 'verses': o, 'empty': empty}, open(f'{OUT}/targum_np/{fn}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print(fn, len(o), 'empty', empty)
