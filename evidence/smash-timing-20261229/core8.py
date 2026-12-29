"""(1) 現用隊在第400關；(2) 金蟾#、饕餮# 裝到新時機隊的每張可裝卡上（假設，未持有），第180與400關。"""
import os;os.environ['MODE']='no'
from core2 import *
from nc import can
if __name__=='__main__':
    Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];A={};B={}
    for p in glob.glob(P+'core4-*.json')+glob.glob(P+'core6-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): A[g]=(tuple(v['隊'][0]),*v['隊'][1:])
    for p in glob.glob(P+'core5-400-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): B[g]=tuple([tuple(v['不含文鴦隊'][0]),*v['不含文鴦隊'][1:]])
    GS=sorted(B,key=int);V=sim([(tuple(Z[g]['j'][0]),*Z[g]['j'][1:3],int(g),400) for g in GS],300,1_220_000_000)
    print('現用隊第400關',dict(zip(GS,[round(x) for x in V])),'平均',round(sum(V)/len(V),1),flush=True);O={'現用400':dict(zip(GS,V))}
    for F,T in ((180,A),(400,B)):
        J=[];L=[];skip=0
        for g,(t,s,w) in T.items():
            J.append((t,s,w,int(g),F));L.append((g,'原隊',''))
            for i,k in enumerate(t):
                c=get(k)['card']
                for z,n in ((2305,'金蟾#'),(2283,'饕餮#')):
                    if not can(c['id'],c['stars'],z): continue
                    q=t[:i]+(var(k,ins=z),)+t[i+1:]
                    if not ok(q): skip+=1;continue
                    J.append((q,s,w,int(g),F));L.append((g,n,get(k)['tw']+'（'+get(k)['ins_tw']+'）'))
        R=sim(J,80,1_230_000_000+F*1000);base={g:r for (g,n,_),r in zip(L,R) if n=='原隊'};D={}
        for (g,n,k),r in zip(L,R):
            if n!='原隊': D.setdefault((n,k),[]).append(r-base[g])
        print(F,'關，超過統率略過',skip,'｜各裝法平均差（組數）',[(n,k,round(sum(v)/len(v),1),len(v)) for (n,k),v in sorted(D.items(),key=lambda x:-sum(x[1])/len(x[1])) if len(v)>=3][:14],flush=True)
        # 每組挑最好的裝法再以新種子驗
        best={}
        for j,(g,n,k),r in zip(J,L,R):
            if n!='原隊' and r>best.get(g,(-1,))[0]: best[g]=(r,j,n,k)
        V2=iter(sim([x for g in best for x in ((*T[g],int(g),F),best[g][1])],300,1_240_000_000+F*1000));o={}
        for g in best: a,b=next(V2),next(V2);o[g]=(a,b,best[g][2],best[g][3]);print(F,g,'原隊',round(a),'→',round(b),best[g][2],'裝',best[g][3],flush=True)
        print(F,'平均',round(sum(x[0] for x in o.values())/len(o),1),'→',round(sum(x[1] for x in o.values())/len(o),1),flush=True);O[str(F)]=o
    json.dump(O,open(P+'core8.json','w',encoding='utf-8'),ensure_ascii=False);print('全部完成')
