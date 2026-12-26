"""南華進弱點組：1★豪氣定位置（換一張非核心卡、放原位或最後），再在最好的兩個位置比 5★ 各銘文。"""
from li1 import *
W=json.load(open('outputs/phone-native/diag79/nh0.json'))['5'];K=next(k for k,x in M.CARDS.items() if x['card']['id']==75 and x['ins_tw']=='豪氣' and x['card']['stars']==1)
def nh(st,ins,name):
    n=f'NH{st}_{ins}'
    if n not in M.CARDS: x=json.loads(json.dumps(M.CARDS[K]));x['card']['stars']=st;x['card']['inscription']=ins;x['ins_tw']=name;M.CARDS[n]=x
    return n
GS=('111','202','301','302','303','306');J=[];L=[]
for g in GS:
    t,s,w,p=TT[g];f=120 if g in('301','302','303') else 150
    for n,x in enumerate(t):
        if M.CARDS[x]['tw'] in('童淵','龐德'): continue
        r=t[:n]+t[n+1:]
        for q in dict.fromkeys((n,len(r))):
            for st,name in((1,'豪氣'),(5,'推拿5')):
                z=r[:q]+[nh(st,W[name] if name in W else M.CARDS[K]['card']['inscription'],name)]+r[q:]
                if cost(z)<=166: J.append((z,s,w,int(g),f));L.append((g,x,q,st))
bat();print(len(J),flush=True);R=M.batch(J,40,1_140_000_000);b1=[]
for g in GS:
    v=sorted([(r[0]*2.5,l,j) for l,r,j in zip(L,R,J) if l[0]==g],key=lambda a:-a[0]);print(g,[(a,M.CARDS[l[1]]['tw'],l[2]+1,f'{l[3]}★') for a,l,_ in v[:5]])
    seen=[]
    for a,l,j in v:
        if l[1:3] not in seen: seen.append(l[1:3]);b1.append((g,l[1],l[2],j))
        if len(seen)==2: break
J=[];L=[]
for g,x,q,j in b1:
    f=j[4];z0=j[0]
    for st,name in [(1,'豪氣')]+[(5,n) for n in W if n!='豪氣']:
        J.append(([nh(st,M.CARDS[K]['card']['inscription'] if name=='豪氣' else W[name],name) if z[:2]=='NH' else z for z in z0],*j[1:]));L.append((g,x,q,st,name))
print(len(J),flush=True);R=M.batch(J,60,1_141_000_000);F=[]
for g,x,q,j in b1:
    v=sorted([(round(r[0]/.6),l[4],l[3],jj) for l,r,jj in zip(L,R,J) if l[:3]==(g,x,q)],key=lambda a:-a[0]);print(g,'換',M.CARDS[x]['tw'],'第',q+1,[(a,n,f'{s}★') for a,n,s,_ in v]);F.append((g,x,q,j,[n for a,n,s,_ in v if s==5][:2]))
json.dump([(g,x,q,j,n) for g,x,q,j,n in F],open('outputs/phone-native/diag79/nh1.json','w'));bat()
