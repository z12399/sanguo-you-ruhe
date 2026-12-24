"""統率吃緊（>=160）的隊補測：拿掉兩張、放第1格或第一個空位；新種子複驗，現用隊同批對照。"""
from c303 import *
C=[(169,2201),(163,2200),(182,2200),(182,2201),(168,2200)]
for i,s in C:
    for st in(1,5):
        x=json.loads(json.dumps(M.CARDS[hyp(i,s)]));x['card']['stars']=st;x['card']['uid']=9500+i;M.CARDS[f'V{i}_{s}_{st}']=x
TT={g:v for g,v in teams().items() if v[3]<97.5 and cost(v[0])>=160}
J=[];L=[]
for g,(t,s,w,p) in TT.items():
    for i,ins in C:
        for a,b in itertools.combinations(range(len(t)),2):
            r=[z for n,z in enumerate(t) if n not in(a,b)]
            for k in dict.fromkeys((0,a)):
                q=r[:k]+[f'V{i}_{ins}_1']+r[k:]
                if cost(q)<=166: J.append((q,s,w,int(g),150 if p>90 else 120));L.append((g,i))
print(list(TT),len(J),flush=True);R=M.batch(J,30,1_080_000_000);o={}
for l,j,r in zip(L,J,R): o.setdefault(l,[]).append((r[0],j))
K=[];LL=[]
for g,(t,s,w,p) in TT.items():
    for f in(120,150): K.append((t,s,w,int(g),f));LL.append((g,0,0,0,f))
for (g,i),v in o.items():
    v.sort(key=lambda a:-a[0])
    for m,(_,j) in enumerate(v[:3]):
        for st in(1,5):
            q=[z[:-1]+str(st) if z[0]=='V' else z for z in j[0]]
            for f in(120,150): K.append((q,j[1],j[2],int(g),f));LL.append((g,i,m,st,f))
print('confirm',len(K),flush=True);R=M.batch(K,150,1_061_000_000)
json.dump([(l,k,r[0]) for l,k,r in zip(LL,K,R)],open('outputs/phone-native/diag79/gv3.json','w'));print('done')
