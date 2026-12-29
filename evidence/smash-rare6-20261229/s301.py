from six6 import *
from lclimb import *
if __name__=='__main__':
    Z=json.load(open('outputs/phone-native/inv/six6d.json',encoding='utf-8'));PD=find('龐德','幻化');J=[];K=[]
    for g in ('301','313'):
        T=set()
        for n in ('基準','龐德:幻化:開陽!'):
            t,s,w=Z[n][g]['j'][:3];T.add((tuple(k.split('|')[0] if k.startswith(PD) else k for k in t),s,w))
        for t,s,w in T:
            for z in ('幻化!','開陽!'):
                q=tuple(var(k,ins=S6[z]) if k==PD and z!='幻化!' else k for k in t)
                for f in (150,170,190,210): J.append((q,s,w,int(g),f));K.append((g,s,w,z))
    R=sim(J,300,2_170_000_000);o={}
    for k,r in zip(K,R): o.setdefault(k,[]).append(r)
    for k,v in sorted(o.items()): print(k,[round(x,1) for x in v],round(sum(v)/4,1))
