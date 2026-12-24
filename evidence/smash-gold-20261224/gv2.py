"""升星對闖天關現用隊的效果：龐德／左慈／呂布／沙摩柯各升 5★，以及全部升滿；同種子對照。"""
from c303 import *
TT={g:v for g,v in teams().items() if v[3]<97.5}
def up(k):
    n='U'+k;x=json.loads(json.dumps(M.CARDS[k]));x['card']['stars']=5;M.CARDS[n]=x;return n
J=[];L=[]
for g,(t,s,w,p) in TT.items():
    ks=[k for k in t if M.CARDS[k]['tw'] in('龐德','左慈','呂布','沙摩柯')]
    V=[('現用',t)]+[(M.CARDS[k]['tw'],[up(z) if z==k else z for z in t]) for k in ks]+[('全部',[up(z) if z in ks else z for z in t])]
    for n,q in V:
        for f in(120,150): J.append((q,s,w,int(g),f));L.append((g,n,f))
print(len(J),flush=True);R=M.batch(J,200,1_070_000_000)
json.dump([(l,r[0]/2) for l,r in zip(L,R)],open('outputs/phone-native/diag79/gv2.json','w'),ensure_ascii=False);print('done')
