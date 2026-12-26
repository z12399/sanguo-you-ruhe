"""網站定稿：12/26 持卡，25 組現用隊（四組換新隊，呂布 302 新舊兩隊），9 個關數各 500 場、全新種子。"""
from r26 import *
import time
A={g:json.load(open(f'outputs/phone-native/diag79/s2-{g}.json')) for g in('200','207','302','306')};T=teams25();FL=[70,80,90,100,110,120,130,140,150];N=500
def new(g,c,s,w):   # 從複驗結果取隊：要含／順序由 (sid,gate) 與隊伍索引決定
    p=A[g][c][0];assert (p[1],p[2])==(s,w),(g,p);return p
L=[]
for g,(t,s,w,_) in T.items():
    if g=='207': L.append((g,'換隊',*new(g,1,3,5)))
    elif g=='200': L.append((g,'換隊',*new(g,1,3,3)))
    elif g=='306': L.append((g,'換隊',*new(g,1,3,5)))
    elif g=='302': L.append((g,'低關',*new(g,2,8,5)));L.append((g,'高關',t,s,w))
    else: L.append((g,'照舊',t,s,w))
for g,k,t,s,w in L: assert cost(t)<=166 and len({M.CARDS[c]['card']['id'] for c in t})==len(t)<=8,g
J=[(t,s,w,int(g),f) for g,_,t,s,w in L for f in FL];print(len(L),len(J)*N,flush=True);bat();t0=time.time();R=[]
for a in range(0,len(J),27): R+=M.batch(J[a:a+27],N,1_700_000_000);print(a,round(time.time()-t0),flush=True)
o=[]
for i,(g,k,t,s,w) in enumerate(L):
    q=[round(x[0]/N*100,1) for x in R[i*9:i*9+9]]
    o.append({'id':g,'kind':k,'sid':s,'gate':w,'rates':q,'team':[{'name':M.CARDS[c]['tw'],'star':M.CARDS[c]['card']['stars'],'level':M.CARDS[c]['card']['level'],'ins':M.CARDS[c]['ins_tw']} for c in t]})
    print(g,k,s,w,q,'、'.join(lab(c) for c in t),flush=True)
json.dump({'floors':FL,'samples':N,'roster':'2026-12-26','teams':o},open('outputs/phone-native/diag79/s3.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
