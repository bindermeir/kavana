"""Build sandbox/stage-NN: cumulative corpus of layers 1..N + astronomy tables. Usage: build_stage.py ROOT N"""
import sys, os, re, json, shutil, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
from stages import LAYERS, HEB
ROOT, N = sys.argv[1], int(sys.argv[2])
WLC = f'{ROOT}/_downloads/morphhb/wlc'; DSS = f'{ROOT}/_work/dss_txt'; DEUT = f'{ROOT}/_downloads/bible_databases_deuterocanonical/sources/en'
NS = '{http://www.bibletechnologies.net/2003/OSIS/namespace}'
CANT = re.compile('[֑-ֽ֯׀׃׆]')   # cantillation, meteg, paseq, sof pasuq handled separately
POINTS = re.compile('[֑-ׇ]')
def load_book(b):
    root = ET.parse(f'{WLC}/{b}.xml').getroot(); verses = {}
    for v in root.iter(NS+'verse'):
        _, c, vs = v.get('osisID').split('.')
        parts = []
        def walk(el):
            for ch in el:
                tag = ch.tag.replace(NS, '')
                if tag == 'note': pass
                elif tag == 'w': parts.append(('w', ''.join(ch.itertext()).replace('/', '')))
                elif tag == 'seg':
                    t = ch.get('type')
                    if t == 'x-maqqef': parts.append(('m', '־'))
                    elif t == 'x-pe': parts.append(('p', ' {פ}'))
                    elif t == 'x-samekh': parts.append(('p', ' {ס}'))
                    elif t == 'x-sof-pasuq': parts.append(('p', '׃'))
                else: walk(ch)
                if tag != 'note' and ch.tail and ch.tail.strip(): pass
        walk(v)
        out = ''
        for k, t in parts:
            if k == 'w': out += ('' if out.endswith('־') or not out else ' ') + t
            else: out += t
        verses[(int(c), int(vs))] = out.strip()
    return verses
def split_half(text, half):
    i = text.find('֑')  # atnach
    if i < 0: return text
    j = text.find(' ', i)
    a, b = (text[:j], text[j:]) if j > 0 else (text, '')
    return a.strip() if half == 'a' else b.strip()
def pointed(t): return CANT.sub('', t)
def consonantal(t): return POINTS.sub('', t.replace('־', ' '))
# source map
SRC = {}
def parse_ref(s):
    m = re.match(r'(\d+):(\d+)([ab]?)$', s); return int(m[1]), int(m[2]), m[3]
for line in open(f'{ROOT}/methodology/pentateuch_sources.tsv', encoding='utf8'):
    if line.startswith('#') or not line.strip(): continue
    f = line.rstrip('\n').split('\t'); b, rng, src = f[0], f[1], f[2]
    lo, hi = (rng.split('-') + [None])[:2]
    c1, v1, h1 = parse_ref(lo)
    if hi is None: c2, v2, h2 = c1, v1, h1
    elif ':' in hi: c2, v2, h2 = parse_ref(hi)
    else: m = re.match(r'(\d+)([ab]?)$', hi); c2, v2, h2 = c1, int(m[1]), m[2]
    SRC.setdefault(b, []).append(((c1, v1, h1), (c2, v2, h2), src))
DEFAULT = {'Gen': 'JE', 'Exod': 'JE', 'Num': 'JE', 'Lev': 'P', 'Deut': 'D'}
def source_of(b, c, v):
    """returns dict half->source, half in {'', 'a', 'b'}"""
    res = {'a': DEFAULT[b], 'b': DEFAULT[b]}
    for (c1, v1, h1), (c2, v2, h2), s in SRC.get(b, []):
        if (c1, v1) <= (c, v) <= (c2, v2):
            ha = 'a' if (c, v) != (c1, v1) or h1 in ('', 'a') else None
            hb = 'b' if (c, v) != (c2, v2) or h2 in ('', 'b') else None
            if (c, v) == (c1, v1) and h1 == 'b': ha = None
            if (c, v) == (c2, v2) and h2 == 'a': hb = None
            if ha: res['a'] = s
            if hb: res['b'] = s
    return res
STAGE = os.environ.get('STAGE_DIR') or f'{ROOT}/sandbox/stage-{N:02d}'
if os.path.exists(STAGE + '/corpus'): shutil.rmtree(STAGE + '/corpus')
os.makedirs(STAGE + '/corpus', exist_ok=True); os.makedirs(STAGE + '/output', exist_ok=True)
cache = {}
manifest = []
SRCNAME = {'JE': 'שכבה לא-כוהנית (JE)', 'D': 'ספר דברים (D)', 'P': 'המקור הכוהני (P)', 'H': 'קובץ הקדושה (H)'}
def write(path, header, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8') as f: f.write(header + '\n' + '\n'.join(lines) + '\n')
used_q = set()
for L in LAYERS[:N]:
    ld = f'{STAGE}/corpus/layer-{L["n"]}'
    for u in L['units']:
        if u[0] in ('torah', 'tanakh'):
            b = u[1]
            if b not in cache: cache[b] = load_book(b)
            V = cache[b]; outc, outp = [], []
            for (c, v), t in sorted(V.items()):
                if u[0] == 'tanakh':
                    if not (u[2] <= c <= u[3]): continue
                    ref, txt = f'{c}:{v}', t
                else:
                    s = source_of(b, c, v)
                    if s['a'] == s['b']:
                        if s['a'] != u[2]: continue
                        ref, txt = f'{c}:{v}', t
                    elif s['a'] == u[2]: ref, txt = f'{c}:{v}א', split_half(t, 'a')
                    elif s['b'] == u[2]: ref, txt = f'{c}:{v}ב', split_half(t, 'b')
                    else: continue
                outc.append(f'{ref}\t{consonantal(txt)}'); outp.append(f'{ref}\t{pointed(txt)}')
            if not outc: continue
            if u[0] == 'torah': name = f'{HEB[b]} - {SRCNAME[u[2]]}'; fn = f'{b}_{u[2]}'
            else:
                rng = '' if (u[2], u[3]) == (1, max(c for c, _ in V)) else f' פרקים {u[2]}-{u[3]}'
                name = f'{HEB[b]}{rng}'; fn = f'{b}_{u[2]}-{u[3]}'
            hdr = f'# {name}\n# שכבה {L["n"]}: {L["title"]} ({L["dating"]})\n# נוסח המסורה (כתב יד לנינגרד), טקסט עיצורי בלבד. פורמט: פרק:פסוק<TAB>טקסט. {{פ}}/{{ס}} = פרשה פתוחה/סתומה. א/ב = חצי פסוק.'
            write(f'{ld}/{fn}.txt', hdr, outc)
            write(f'{ld}/pointed/{fn}.txt', hdr.replace('טקסט עיצורי בלבד', 'עם ניקוד המסורה (ללא טעמים) - הניקוד הוא תוספת מאוחרת, לעיון משני בלבד'), outp)
            manifest.append((L['n'], name, f'layer-{L["n"]}/{fn}.txt', len(outc)))
        elif u[0] in ('enoch', 'jub'):
            fn = '1-enoch/1-enoch.json' if u[0] == 'enoch' else 'book-of-jubilees/book-of-jubilees.json'
            chs = json.load(open(f'{DEUT}/{fn}'))['books'][0]['chapters']
            out = []
            for c in chs:
                if u[0] == 'enoch' and not (u[1] <= c['chapter'] <= u[2]): continue
                for v in c['verses']:
                    t = v['text']
                    t = re.sub(r'\s*\[[\d\s,\-–()?]*(?:A\.\s?[Mm]\.?|Anno Mundi)?\s*\]', '', t)   # Charles' Anno Mundi computations / bare year ranges
                    t = re.sub(r'\s*\d[\d\s,\-–()?]*(?:A\.\s?[Mm]\.?|Anno Mundi)\]?', '', t)        # same, with a missing opening bracket
                    t = re.sub(r'\s*\[\d+:\d+[a-z]?\]', '', t)                   # cross references
                    t = re.sub(r'\s*\((?:lit\.|i\.e\.|cf\.|Gr\.|Eth\.|or )[^)]*\)', '', t)  # translator notes
                    out.append(f'{c["chapter"]}:{v["verse"]}\t{t.strip()}')
            if u[0] == 'enoch':
                name = f'ספר חנוך א פרקים {u[1]}-{u[2]}'; f2 = f'1Enoch_{u[1]}-{u[2]}'
            else: name = 'ספר היובלים'; f2 = 'Jubilees'
            hdr = (f'# {name}\n# שכבה {L["n"]}: {L["title"]} ({L["dating"]})\n'
                   '# הנוסח המלא שרד רק בגעז (אתיופית). כאן: תרגום אנגלי של R.H. Charles (1917), נחלת הכלל. הוסרו חישובי שנים, הפניות והערות המתרגם.\n'
                   '# מילים בסוגריים עגולים ( ) הן השלמות של המתרגם לצורך התחביר. סימנים אחרים של המתרגם ([ ], < >, ~ ~, ⌈ ⌉, † †) הם סימני ביקורת נוסח שלו (תוספת משוערת, שיבוש וכד\'); אינם חלק מהטקסט העתיק ואין לבסס עליהם מסקנה. השוואה לקטעים המקוריים מקומראן מומלצת היכן שקיימים.')
            write(f'{ld}/{f2}.txt', hdr, out); manifest.append((L['n'], name, f'layer-{L["n"]}/{f2}.txt', len(out)))
        elif u[0] in ('qumran', 'qumran_rest'):
            if u[0] == 'qumran': names = u[1]
            else:
                allq = sorted(x[:-4] for x in os.listdir(f'{DSS}/nonbiblical'))
                names = [x for x in allq if x not in used_q]
            for q in names:
                p = f'{DSS}/nonbiblical/{q}.txt'
                if not os.path.exists(p): print('missing', q); continue
                used_q.add(q)
                txt = open(p, encoding='utf8').read().split('\n', 1)
                note = ''
                if q == 'CD': note = '\n# שים לב: "ברית דמשק" - העותק הזה נמצא בגניזת קהיר (ימי הביניים). עותקים קדומים של אותו חיבור נמצאו בקומראן (4Q266-273).'
                hdr = (f'{txt[0]}\n# שכבה {L["n"]}: {L["title"]} ({L["dating"]})\n'
                       '# תעתיק Abegg. סימון: [ ] = אותיות שהושלמו ע"י עורך מודרני (לא נראות בכתב היד); {N} = סימני מספר קדומים, בערכם המספרי; ◦ = אות חסרה/לא קריאה; # = אות לא ודאית. פורמט: עמודה/קטע:שורה<TAB>טקסט' + note)
                write(f'{ld}/qumran/{q}.txt', hdr, [txt[1].rstrip('\n')])
                manifest.append((L['n'], f'קומראן {q}', f'layer-{L["n"]}/qumran/{q}.txt', txt[1].count('\n')))
        elif u[0] == 'qumran_bib':
            for q in sorted(x[:-4] for x in os.listdir(f'{DSS}/biblical')):
                txt = open(f'{DSS}/biblical/{q}.txt', encoding='utf8').read().split('\n', 1)
                hdr = (f'{txt[0]}\n# שכבה {L["n"]}: {L["title"]} ({L["dating"]})\n'
                       '# מגילה מקראית מקומראן, תעתיק Abegg. סימון: [ ] = אותיות שהושלמו ע"י עורך מודרני (לא נראות בכתב היד; בכתבי יד מקראיים העורכים משלימים לרוב לפי נוסח המסורה, ולכן השלמה אינה ראיה לנוסח); {N} = סימני מספר; ◦ = אות חסרה/לא קריאה; # = אות לא ודאית. פורמט: עמודה/קטע:שורה [ספר פרק:פסוק לפי ההתאמה של העורך]<TAB>טקסט. ההשוואה לנוסח המסורה: קבצי השכבות 1-8 באותו קורפוס.')
                write(f'{ld}/biblical-scrolls/{q}.txt', hdr, [txt[1].rstrip('\n')])
                manifest.append((L['n'], f'מגילה מקראית {q}', f'layer-{L["n"]}/biblical-scrolls/{q}.txt', txt[1].count('\n')))
        elif u[0] == 'sp':
            SPN = {'Genesis':'Gen','Exodus':'Exod','Leviticus':'Lev','Numbers':'Num','Deuteronomy':'Deut'}
            for full, b in SPN.items():
                lines = open(f'{ROOT}/_work/sp/{full}.txt', encoding='utf8').read().rstrip('\n').split('\n')
                hdr = (f'# {HEB[b]} - נוסח השומרונים (התורה השומרונית)\n# שכבה {L["n"]}: {L["title"]}\n'
                       '# עד נוסח עברי. כתבי יד מימי הביניים: MS Dublin Chester Beatty Library 751 (בראשית א - דברים לב:לו) ו-MS Garizim 1 (דברים לב:לו ב - לד), במהדורת Schorch (פרויקט CACCHT, Text-Fabric 7.5.1, CC BY-NC 4.0). טקסט עיצורי. '
                       'פורמט: פרק:פסוק<TAB>טקסט; אם קיים: «מהדורת טל-פלורנטין: מילה כאן→מילה שם (סוג ההבדל)» = קריאה שונה במהדורה אחרת של הנוסח השומרוני. מספור הפסוקים לפי המהדורה; תוספות שאין במסורה מקובצות תחת מספר הפסוק הסמוך. ההשוואה לנוסח המסורה: קבצי התורה בשכבות 1-4.')
                write(f'{ld}/samaritan/{b}_SP.txt', hdr, lines)
                manifest.append((L['n'], f'{HEB[b]} - נוסח השומרונים', f'layer-{L["n"]}/samaritan/{b}_SP.txt', len(lines)))
        elif u[0] == 'lxx':
            LX = [('Gen','בראשית'),('Exod','שמות'),('Lev','ויקרא'),('Num','במדבר'),('Deut','דברים'),('JoshB','יהושע (נוסח B)'),('JoshA','יהושע (נוסח A)'),
                  ('JudgB','שופטים (נוסח B)'),('JudgA','שופטים (נוסח A)'),('Ruth','רות'),('1Sam','שמואל א (ממלכות א)'),('2Sam','שמואל ב (ממלכות ב)'),
                  ('1Kgs','מלכים א (ממלכות ג)'),('2Kgs','מלכים ב (ממלכות ד)'),('1Chr','דברי הימים א'),('2Chr','דברי הימים ב'),('Ezra','עזרא (עזרא ב׳ א-י)'),
                  ('Neh','נחמיה (עזרא ב׳ יא-כג)'),('Esth','אסתר (עם התוספות היווניות)'),('Job','איוב'),('Ps','תהלים'),('Prov','משלי'),('Qoh','קהלת'),
                  ('Cant','שיר השירים'),('Isa','ישעיהו'),('Jer','ירמיהו'),('Lam','איכה'),('Ezek','יחזקאל'),('DanOG','דניאל (התרגום הישן)'),
                  ('DanTh','דניאל (נוסח תאודוטיון)'),('Hos','הושע'),('Joel','יואל'),('Amos','עמוס'),('Obad','עובדיה'),('Jonah','יונה'),('Mic','מיכה'),
                  ('Nah','נחום'),('Hab','חבקוק'),('Zeph','צפניה'),('Hag','חגי'),('Zech','זכריה'),('Mal','מלאכי')]
            for b, heb in LX:
                lines = open(f'{ROOT}/_work/lxx/{b}.txt', encoding='utf8').read().rstrip('\n').split('\n')
                hdr = (f'# {heb} - תרגום השבעים (יוונית)\n# שכבה {L["n"]}: {L["title"]}\n'
                       '# תרגום יווני של המקרא. כאן: המהדורה הביקורתית של Rahlfs (1935), קובץ eliranwong/LXX-Rahlfs-1935 (CC BY-NC-SA 4.0); תגי הדקדוק הוסרו. '
                       'זהו תרגום: הוא עד עקיף לנוסח העברי שממנו תורגם, ואינו שווה לו. המהדורה היא שחזור מודרני מכתבי יד יווניים מאוחרים יותר. '
                       'מספור הפרקים והפסוקים לפי המהדורה, ועלול להיות שונה מהמסורה (במיוחד בתהלים, בירמיהו, בשמות לה-מ ובאסתר). ספרים שאינם במקרא העברי (ספרים חיצוניים) לא נכללו. פורמט: פרק:פסוק<TAB>טקסט.')
                write(f'{ld}/lxx/{b}_LXX.txt', hdr, lines)
                manifest.append((L['n'], f'{heb} - תרגום השבעים', f'layer-{L["n"]}/lxx/{b}_LXX.txt', len(lines)))
        elif u[0] == 'lxx_apoc':
            AP = [('Sir','חכמת בן סירא'),('1Mac','מקבים א'),('2Mac','מקבים ב'),('3Mac','מקבים ג'),('4Mac','מקבים ד'),('1Esdr','עזרא א׳ היווני (Esdras A)'),
                  ('TobBA','טוביה (נוסח BA)'),('TobS','טוביה (נוסח S)'),('Jdt','יהודית'),('Wis','חכמת שלמה'),('Bar','ברוך'),('EpJer','איגרת ירמיהו'),
                  ('PsSol','מזמורי שלמה'),('Od','אודות (שירות)'),('SusOG','שושנה (התרגום הישן)'),('SusTh','שושנה (נוסח תאודוטיון)'),
                  ('BelOG','בל והדרקון (התרגום הישן)'),('BelTh','בל והדרקון (נוסח תאודוטיון)')]
            for b, heb in AP:
                lines = open(f'{ROOT}/_work/lxx/{b}.txt', encoding='utf8').read().rstrip('\n').split('\n')
                hdr = (f'# {heb} - יוונית (תרגום השבעים)\n# שכבה {L["n"]}: {L["title"]} ({L["dating"]})\n'
                       '# ספר שאינו במקרא העברי ונשמר בקובץ היווני. מהדורת Rahlfs (1935), קובץ eliranwong/LXX-Rahlfs-1935 (CC BY-NC-SA 4.0); תגי הדקדוק הוסרו. '
                       'חלק מהספרים הם תרגום ממקור עברי או ארמי שאבד, וחלקם נכתבו ביוונית; הטקסט עצמו אינו אומר תמיד מה המקרה. קטעים עבריים/ארמיים של בן סירא (2Q18) וטוביה (4Q196-4Q200) נמצאים בשכבה 8. '
                       'מספור לפי המהדורה. פורמט: פרק:פסוק<TAB>טקסט.')
                write(f'{ld}/lxx-apocrypha/{b}_LXX.txt', hdr, lines)
                manifest.append((L['n'], f'{heb} - יוונית', f'layer-{L["n"]}/lxx-apocrypha/{b}_LXX.txt', len(lines)))
        elif u[0] == 'targum':
            TN = {'onqelos':'תרגום אונקלוס','neofiti_full':'תרגום נאופיטי','pseudo_jonathan':'תרגום "יונתן" לתורה (פסאודו-יונתן)'}
            for fn in sorted(os.listdir(f'{ROOT}/_work/targum')):
                tname, bk = fn[:-4].split('__')
                heb = TN.get(tname) or ('תרגום הקטעים ' + tname.split('_')[-1].upper() if tname.startswith('fragment') else 'קטע תרגום מהגניזה ' + tname.split('fragment_')[-1].upper())
                lines = open(f'{ROOT}/_work/targum/{fn}', encoding='utf8').read().rstrip('\n').split('\n')
                hdr = (f'# {heb} - {bk}\n# שכבה {L["n"]}: {L["title"]}\n'
                       '# תרגום ארמי לתורה. מקור: ETCBC Targum Corpus (Text-Fabric 0.1, CC BY-NC 4.0), על בסיס טקסטים של CAL. כתבי יד מימי הביניים (גניזת קהיר, כ"י נאופיטי 1, כ"י פסאודו-יונתן, מהדורות אונקלוס). '
                       'זה תרגום עם הרחבות פרשניות: עד עקיף לנוסח העברי. שילובי מילים בלי רווח (למשל "מנשׁבאמתנשׁבא") הם נוסח הבסיס יחד עם קריאה חלופית שבכתב היד, כפי שהם בקובץ המקור. פורמט: פרק:פסוק<TAB>טקסט.')
                write(f'{ld}/targum/{tname}__{bk}.txt', hdr, lines)
                manifest.append((L['n'], f'{heb} - {bk}', f'layer-{L["n"]}/targum/{tname}__{bk}.txt', len(lines)))
        elif u[0] == 'peshitta':
            for fn in sorted(os.listdir(f'{ROOT}/_work/peshitta')):
                lines = open(f'{ROOT}/_work/peshitta/{fn}', encoding='utf8').read().rstrip('\n').split('\n')
                hdr = (f'# {fn[:-4]} - פשיטתא (סורית)\n# שכבה {L["n"]}: {L["title"]}\n'
                       '# התרגום הסורי של המקרא ושל ספרים חיצוניים. מקור: ETCBC/peshitta (plain 0.2, CC BY-NC 4.0): הטקסט הראשי של מהדורת ליידן, ובספרים האחרים קודקס אמברוזיאנוס. '
                       'זה תרגום: עד עקיף לנוסח שממנו תורגם. מספור לפי המקור. פורמט: פרק:פסוק<TAB>טקסט.')
                write(f'{ld}/peshitta/{fn}', hdr, lines)
                manifest.append((L['n'], f'פשיטתא {fn[:-4]}', f'layer-{L["n"]}/peshitta/{fn}', len(lines)))
        elif u[0] == 'bensira_heb':
            for fn in sorted(os.listdir(f'{ROOT}/_work/bensira_heb')):
                lines = open(f'{ROOT}/_work/bensira_heb/{fn}', encoding='utf8').read().rstrip('\n').split('\n')
                ms = fn[3:-4]
                hdr = (f'# בן סירא העברי - כתב יד {ms}\n# שכבה {L["n"]}: {L["title"]}\n'
                       '# מקור: טבלאות ההשוואה מילה-מילה של metz-theolab/Variant_Analysis_of_Ben_Sira_Hebrew_Manuscripts (בלי קובץ רישיון), שהורכבו כאן מחדש לפי כתב יד ופסוק. '
                       'כתבי היד: M = מגילת מצדה; A-F = גניזת קהיר (ימי הביניים); 11QPsa = 11Q5; "mg" = הערת שוליים בכתב היד. '
                       'זו הרכבה מכנית: ייתכנו כפילויות או חוסרים בגבולות הקטעים, ותווית הפסוק כפי שבקובץ המקור (גם צורות כמו "25b/43:1a"). סימנים על אותיות (למשל ֟, ̊) הם סימני וודאות של המהדירים. פורמט: פרק:פסוק<TAB>טקסט.')
                write(f'{ld}/bensira-hebrew/{fn}', hdr, lines)
                manifest.append((L['n'], f'בן סירא העברי כ"י {ms}', f'layer-{L["n"]}/bensira-hebrew/{fn}', len(lines)))
        elif u[0] == 'bensira_tei':
            NM = {'a':'A (גניזת קהיר)','b':'B (גניזת קהיר)','c':'C (גניזת קהיר)','d':'D (גניזת קהיר)','e':'E (גניזת קהיר)','f':'F (גניזת קהיר)','masada':'M (מגילת מצדה)','11QPsa':'11QPsa (קומראן)','2Q18':'2Q18 (קומראן)'}
            for fn in sorted(os.listdir(f'{ROOT}/_work/bensira_tei')):
                ms = fn[3:-4]; lines = open(f'{ROOT}/_work/bensira_tei/{fn}', encoding='utf8').read().rstrip('\n').split('\n')
                hdr = (f'# בן סירא העברי - כתב יד {NM[ms]}\n# שכבה {L["n"]}: {L["title"]}\n'
                       '# תעתיק: F. M. Rey, E. D. Reymond, A Critical Edition of the Hebrew Manuscripts of Ben Sira (2024), קובצי metz-theolab/bensira-xml (CC BY-SA 4.0). מחליף את ההרכבה המכנית שבשכבה 11 (layer-11/bensira-hebrew); בסתירה ביניהם - הקובץ הזה קובע.\n'
                       '# סימון: [ ] = אותיות שהשלימו המהדירים, אינן נראות (אינן ראיה); [… ] = חסר בכתב היד; ◦ = אות לא קריאה; נקודה או עיגול מעל אות = קריאה לא ודאית; / = סוף צלע; "שוליים" = הערה שכתובה בשולי כתב היד או מעל השורה. '
                       'פורמט: פרק:פסוק<TAB>טקסט<TAB>(דף ושורה). הסדר כסדר השורות בכתב היד; מספור הפסוקים לפי המהדורה ועשוי להיות שונה מהיוונית. פסוק שאינו מופיע = לא שרד בכתב היד הזה.')
                write(f'{ld}/bensira-hebrew/{fn}', hdr, lines); manifest.append((L['n'], f'בן סירא העברי כ"י {NM[ms]}', f'layer-{L["n"]}/bensira-hebrew/{fn}', len(lines)))
        elif u[0] == 'targum_np':
            for fn in sorted(os.listdir(f'{ROOT}/_work/targum_np')):
                j = json.load(open(f'{ROOT}/_work/targum_np/{fn}', encoding='utf8'))
                f2 = re.sub(r'[^A-Za-z0-9]+', '_', j['title']) + ('_YemenMSS' if 'Yemen' in j['version'] else '') + '.txt'
                hdr = (f'# {j["title"]} - תרגום ארמי\n# שכבה {L["n"]}: {L["title"]}\n# מהדורה: {j["version"]}, דרך Sefaria. כתב היד שמאחורי הנוסח ותאריכו אינם מצוינים בקובץ.\n'
                       '# זהו תרגום, לפעמים עם הרחבות פרשניות: עד עקיף לנוסח העברי. טקסט בסוגריים שמתחיל ב-ס"א או נ"א = קריאה אחרת שהמדפיס רשם. פורמט: פרק:פסוק<TAB>טקסט.')
                write(f'{ld}/targum/{f2}', hdr + ' טקסט עיצורי.', [f'{r}\t{consonantal(t)}' for r, t in j['verses']])
                write(f'{ld}/targum/pointed/{f2}', hdr + ' עם ניקוד המהדורה - לעיון משני.', [f'{r}\t{t}' for r, t in j['verses']])
                manifest.append((L['n'], j['title'], f'layer-{L["n"]}/targum/{f2}', len(j['verses'])))
    if L['n'] < N: pass
# astronomy
if os.path.exists(STAGE + '/astronomy'): shutil.rmtree(STAGE + '/astronomy')
shutil.copytree(f'{ROOT}/_work/astronomy', STAGE + '/astronomy')
with open(f'{STAGE}/corpus/MANIFEST.tsv', 'w', encoding='utf8') as f:
    f.write('שכבה\tיחידה\tקובץ\tשורות\n' + '\n'.join('\t'.join(map(str, r)) for r in manifest) + '\n')
shutil.copy(f'{ROOT}/tools/build/sandbox_readme.md', STAGE + '/README.md')
print(STAGE, len(manifest), 'units')
