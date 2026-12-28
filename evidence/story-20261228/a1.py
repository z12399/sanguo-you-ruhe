from nh import *
A=[YJ,CW,MO,JY,DX,ZC,XS,ZJ]; B=[MO,YJ,JY,DX,ZC,WY,XS]; Cc=[YJ,MO,JY,DX,ZC,XS,ZJ,BS]
hf=json.loads(sp.run(['git','show','origin/main:evidence/smash-invest-20261228/high-floors.json'],capture_output=True).stdout.decode('utf8'))
import opencc; t2s=opencc.OpenCC('t2s')
def find(c):
    q=[x for x in cards if nm[cid(x)]==t2s.convert(c['name']).replace('乞','乞') and C(x)['card']['stars']==c['star'] and C(x)['card']['level']==c['level'] and SK.get(C(x)['card']['inscription'],'')==t2s.convert(c['ins'])]
    if not q: print('找不到',c); return None
    return q[0]
V=[]; seen=set()
for a in (A,B,Cc):
    for s,g in ((8,3),(8,4),(8,5),(3,3),(5,3),(11,3)): V.append((a,s,g))
for t in hf['teams']:
    a=[find(c) for c in t['team']]
    if None in a or tuple(a) in seen or not valid(K,a): continue
    seen.add(tuple(a)); V+= [(a,t['sid'],t['gate'])]+([(a,8,3)] if t['sid']!=8 else [])
print(len(V),ready())
run('a1',K,V,80000000,48); rep('a1',60)
run('a1e0',K,V[:18],80000000,48,eg=0); print('敵兵法第3回合起'); rep('a1e0',8)
