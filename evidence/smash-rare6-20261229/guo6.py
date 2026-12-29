"""諸葛果 5★（未持有）配哪顆六階：沿用他的 20 組隊換銘文；另試第1格貪狼!（吃隊友）。再新種子換算多爬幾關。"""
from ladder2 import *
from six6 import S6
from nc import can
from lclimb import climb,steady
O=json.load(open('outputs/phone-native/inv/guo2-豪氣.json',encoding='utf-8'))['果5'];H=new(155,2200,70,5)
Z6={'豪氣':2200,'神速':2201,**{z:i for z,i in S6.items() if can(155,5,i)}}
def vs(g,z):
    t,s,w=O[g]['j'][:3];t=tuple(t);n=new(155,Z6[z],70,5);o=[]
    if H in t:
        o.append(tuple(n if k==H else k for k in t))
        if z=='貪狼!':
            r=tuple(k for k in t if k!=H);o.append((n,)+r)
            if TY in r: o.append((n,)+tuple(k for k in r if k!=TY))
    return [(q,s,w) for q in o if ok(q)]
if __name__=='__main__':
    print('不能裝',[z for z in S6 if z not in Z6],flush=True);J=[];K=[]
    for g in GR:
        for z in Z6:
            for q in vs(g,z):
                for f in (180,230): J.append((*q,int(g),f));K.append((z,g,q))
    R=sim(J,48,2_150_000_000);A={};
    for (z,g,q),a,b in zip(K[::2],R[::2],R[1::2]): A.setdefault(z,{}).setdefault(g,[]).append(((a+b)/2,q))
    b={g:v[0][0] for g,v in A['豪氣'].items()};o=sorted(((sum(max(x[0] for x in v)-b[g] for g,v in d.items())/26,z) for z,d in A.items()),reverse=True)
    for a,z in o: print(f'{z} {a:+.2f}｜',' '.join(f'{g}{max(x[0] for x in v)-b[g]:+.0f}' for g,v in sorted(A[z].items(),key=lambda y:-(max(x[0] for x in y[1])-b[y[0]]))[:6]),flush=True)
    W={}
    for z in ['豪氣']+[z for _,z in o if z!='豪氣'][:4]:
        P={};
        for g in GR:
            c=[(max(O[g]['v'].values()) and -1,tuple(O[g]['j'][0]),*O[g]['j'][1:3])] if H not in O[g]['j'][0] else []
            for d in {'豪氣',z} if z!='豪氣' else {'豪氣'}:
                if d==z: c+=[(r,*q) for r,q in A.get(z,{}).get(g,[])]
            P[g]=max(c,key=lambda x:x[0])[1:] if c else (tuple(O[g]['j'][0]),*O[g]['j'][1:3])
        J=[(*P[g],int(g),f) for g in GR for f in FC];it=iter(sim(J,200,2_160_000_000));W[z]={g:{'j':P[g],'v':{str(f):next(it) for f in FC}} for g in GR}
        print(f'{z}｜第一週 {climb(W[z],127)[0]:.1f}｜穩定 {steady(W[z])[0]:.1f}',flush=True)
    json.dump(W,open('outputs/phone-native/inv/guo6.json','w',encoding='utf-8'),ensure_ascii=False)
