"""Download the Targums to Prophets and Writings from Sefaria's public bucket (index: books.json). Usage: fetch_stage12.py DOWNLOADS_DIR"""
import json, sys, os, urllib.request, hashlib
D = sys.argv[1] + '/sefaria'; os.makedirs(D + '/targum', exist_ok=True)
TORAH = ('Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy')
rows = []
for b in json.load(open(D + '/books.json'))['books']:
    t = b['title']
    if b['language'] != 'Hebrew' or b['versionTitle'] == 'merged': continue
    if not (t.startswith(('Targum Jonathan on', 'Aramaic Targum to', 'Targum of I', 'Targum Sheni'))): continue
    if t.startswith('Targum Jonathan') and t.endswith(TORAH): continue
    fn = (t + ' - ' + b['versionTitle']).replace('/', '_') + '.json'
    data = urllib.request.urlopen(b['json_url'], timeout=90).read()
    open(f'{D}/targum/{fn}', 'wb').write(data)
    j = json.loads(data)
    rows.append((t, b['versionTitle'], j.get('license', ''), j.get('versionSource', ''), len(data), hashlib.sha256(data).hexdigest()[:16]))
open(D + '/targum/INDEX.tsv', 'w', encoding='utf8').write('\n'.join('\t'.join(map(str, r)) for r in rows) + '\n')
for r in rows: print(*r, sep=' | ')
