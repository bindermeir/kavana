"""Compare our shift-0 computation with _work/astronomy/lunations_jerusalem.tsv (1000 BCE-70 CE)."""
import ephem, math, csv, sys
ROOT='/home/user/kavana/calendar-research'
DUB=2415020
def dn(s):
    return int(math.floor(float(ephem.Date(s))+0.5))+DUB if s else None
ref={}
with open(f'{ROOT}/_work/astronomy/lunations_jerusalem.tsv') as f:
    r=csv.reader(f,delimiter='\t'); next(r)
    for row in r:
        ref[int(float(row[4])*10)]=(dn(row[8]),dn(row[12]),dn(row[16]))
ours={}
with open('data/lun_shift_0h.tsv') as f:
    r=csv.DictReader(f,delimiter='\t')
    for row in r:
        k=int(float(row['conj_jd'])*10)
        g=lambda c: int(row[c]) if row[c] else None
        ours[k]=(g('B_day'),g('C_day'),g('last_day'))
common=[]
for k in list(ref):
    for kk in (k,k-1,k+1):
        if kk in ours: ours[k]=ours[kk]; common.append(k); break
print('ref',len(ref),'common',len(common))
for i,n in enumerate(('B','C','last')):
    diff=[k for k in common if ref[k][i]!=ours[k][i]]
    print(n,'mismatches',len(diff), [(k,ref[k][i],ours[k][i]) for k in diff[:5]])
