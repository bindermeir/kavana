"""Build results/calendars/index.html from data.py. Usage: python3 -B build.py ROOT"""
import sys, json, subprocess, os
ROOT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../build'); sys.dont_write_bytecode = True
from data import SYS
from check_courses import C, L, date, doy
out = subprocess.run([sys.executable, '-B', HERE + '/verify.py', ROOT], capture_output=True, text=True).stdout; print(out.strip().split('\n')[-1]); assert 'failed 0' in out
B = {'Exod_JE':'שמות','Exod_P':'שמות','Deut_D':'דברים','Lev_H':'ויקרא','Lev_P':'ויקרא','Num_P':'במדבר','Gen_P':'בראשית','Ezek_1-48':'יחזקאל','Zech_1-8':'זכריה','Ezra_1-10':'עזרא','Neh_1-13':'נחמיה','1Chr_1-29':'דה"א','2Chr_1-36':'דה"ב','Esth_1-10':'אסתר','Ps_1-150':'תהלים','1Kgs_1-22':'מל"א','2Kgs_1-25':'מל"ב','Josh_1-24':'יהושע','1Sam_1-31':'שמ"א','1Enoch_72-82':'חנוך','Jubilees':'יובלים','1Mac_LXX':'מק"א','2Mac_LXX':'מק"ב','Jdt_LXX':'יהודית','11Q19':'מגילת המקדש 11Q19'}
def num(n):
    n = int(n); t = {15:'טו',16:'טז'}; s = ''
    for v, c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק')):
        while n >= v: s += c; n -= v
    if n in t: return s + t[n]
    return s + ('', *'יכלמנסעפצ')[n // 10] + ('', *'אבגדהוזחט')[n % 10]
def ref(f, r):
    b = f.split('/')[-1]; nm = B.get(b, b)
    return f'{nm} {r}' if 'qumran' in f else f'{nm} {num(r.split(":")[0])}:{num(r.split(":")[1])}'
for s in SYS:
    for x in s['par'] + s['fe']: x['c'] = [dict(w=w, r=ref(f, r)) for f, r, w in x['c']]
n = doy(1, 30); ln = 29; ser = []; k = 0                       # 4Q320: the 29/30 series, a three-year cycle of 37 entries
while n < 3 * 364:
    ser.append(date(n)); k += 1; ln = 30 if k % 37 == 36 else (30 if ln == 29 else 29); n += ln
MX = dict(je=[1,0,0,0,0,0,0,0,0], d=[1,1,0,0,0,0,0,0,0], p=[1,1,1,'עם השמש',0,0,0,0,0], ez=[1,1,1,0,0,0,0,0,0], pe=[1,1,1,1,0,0,0,0,0], en=[0,1,0,'חודש ירח לצד',1,1,0,0,0], ju=[1,1,1,'נשלל',0,1,0,0,0], q=[1,1,1,'סדרה לצד',1,1,1,0,0], ma=[1,1,0,0,0,0,0,0,0])
h = open(HERE + '/template.html', encoding='utf8').read(); p = HERE + '/q503.html'
j = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
for a, b in (('@@DATA@@', j(SYS)), ('@@COURSES@@', j(C)), ('@@SERIES@@', j(ser)), ('@@MATRIX@@', j(MX)), ('@@Q503@@', open(p, encoding='utf8').read() if os.path.exists(p) else ''), ('@@REEXAM@@', open(HERE + '/reexam.html', encoding='utf8').read())): h = h.replace(a, b)
os.makedirs(ROOT + '/results/calendars', exist_ok=True); open(ROOT + '/results/calendars/index.html', 'w', encoding='utf8').write(h); print(len(h))
