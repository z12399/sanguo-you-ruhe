"""水鏡先生普通：虞翻開路（簡單難度有效的做法），搭沙摩柯與其他換卡。"""
from cl import *
YF=[x for x in cards if nm[cid(x)]=='虞翻']; print([(x,desc(x),cost([x])) for x in YF])
B=[145,191,213,220,229,100,175]; V=[];S=set()
def add(a):
    if len(a)<=8 and tuple(a) not in S and valid('192_2',a): S.add(tuple(a)); V.append((a,0,3))
for y in YF:
    for b in (B,[145,213,191]+B[3:],[145,213,298]+B[3:],[145,298,213]+B[3:],[298,145,213]+B[3:],[145,213,191,298]+B[4:],[145,213,191,220,298]+B[5:],B[:5]+[298,175],B[:5]+[100,298],B[:6]+[298],B[:5]+[175,100]):
        for p in (0,1,2): add(b[:p]+[y]+b[p:])
print(len(V)); run('yf1','192_2',V,1300000000,256,chunk=8000); o=sorted(summary('yf1',show=False),key=lambda r:-r['wins']); [print(fmt(r),r['team']) for r in o[:5]]
V=[(r['team'],0,3) for r in o[:5]]; run('yf2','192_2',V,1300100000,2048,chunk=8000); [print(fmt(r),'±%.1f'%(100*r['ci']),r['team']) for r in sorted(summary('yf2',show=False),key=lambda r:-r['wins'])]
