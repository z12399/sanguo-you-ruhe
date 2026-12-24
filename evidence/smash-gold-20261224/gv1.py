"""金券四候選（1★70／5★70）× 現用勝率 <97.5% 的敵陣：換一張現用卡，放第1／原位／最後。先篩後以新種子複驗。"""
from c303 import *
def mk(i,ins,st):
    k=hyp(i,ins);x=json.loads(json.dumps(M.CARDS[k]));x['card']['stars']=st;x['card']['uid']=9500+i;n=f'V{i}_{ins}_{st}';M.CARDS[n]=x;return n
C=[(169,2201),(163,2200),(182,2200),(182,2201),(168,2200)]
for i,s in C:
    for st in(1,5): mk(i,s,st)
TT={g:v for g,v in teams().items() if v[3]<97.5}
def fl(p): return 150 if p>90 else 120
J=[];L=[]
for g,(t,s,w,p) in TT.items():
    for i,ins in C:
        for n in range(len(t)):
            b=t[:n]+t[n+1:]
            for k in dict.fromkeys((0,n,len(b))):
                q=b[:k]+[f'V{i}_{ins}_1']+b[k:]
                if cost(q)<=166: J.append((q,s,w,int(g),fl(p)));L.append((g,i))
print(len(J),flush=True);R=M.batch(J,40,1_060_000_000);o={}
for l,j,r in zip(L,J,R): o.setdefault(l,[]).append((r[0],j))
K=[];LL=[]
for g,(t,s,w,p) in TT.items():
    for f in(120,150): K.append((t,s,w,int(g),f));LL.append((g,0,0,0,f))
for (g,i),v in o.items():
    v.sort(key=lambda a:-a[0])
    for m,(_,j) in enumerate(v[:2]):
        for st in(1,5):
            q=[z[:-1]+str(st) if z[0]=='V' else z for z in j[0]]
            for f in(120,150): K.append((q,j[1],j[2],int(g),f));LL.append((g,i,m,st,f))
print('confirm',len(K),flush=True);R=M.batch(K,150,1_061_000_000)
json.dump([(l,k,r[0]) for l,k,r in zip(LL,K,R)],open('outputs/phone-native/diag79/gv1.json','w'));print('done')
