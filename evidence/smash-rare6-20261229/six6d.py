"""六階→多爬幾關：同 ladder2 的選隊／計分種子；換銘文後舊銘文不能再用（嚴格）。參數：每個投資用 , 分隔，組合用 +，格式 卡名:原銘文:新銘文"""
import sys
A=sys.argv[1:];sys.argv=['x']
from ladder2 import *
from six6 import S6,D as D6
from lclimb import climb,steady
S6E={**S6,'豪氣':2200,'神速':2201,'冥陣':2203}
OUT='outputs/phone-native/inv/six6d.json'
def cands(g,ch):
    """ch: {原卡鍵: 新卡鍵}"""
    O={}
    for t,s,w in struct(g,False):
        q=tuple(ch.get(k,k) for k in t)
        if ok(q): O[(q,s,w)]=1
    for tag in 'cab':
        v=D6.get(f'{tag}{g}',{'v':{}})['v']
        for p,L in v.items():
            k,z=json.loads(p)
            if k in ch and ch[k]==var(k,ins=S6[z]):
                for r,q,s,w in L[:3]:
                    q=tuple(q);q=tuple(ch.get(a,a) for a in q)
                    if ok(q): O[(q,s,w)]=1
    return list(O)
if __name__=='__main__':
    C=json.load(open(CF_)) if os.path.exists(CF_) else {};key=lambda j,n:json.dumps([list(j[0]),*j[1:],n])
    def run(J,n,sd):
        T=[j for j in {key(j,n):j for j in J}.values() if key(j,n) not in C]
        for j,r in zip(T,sim(T,n,sd) if T else []): C[key(j,n)]=r
        json.dump(C,open(CF_,'w'));return [C[key(j,n)] for j in J],len(T)
    Z=json.load(open(OUT,encoding='utf-8')) if os.path.exists(OUT) else {}
    for name in ['基準']+A:
        t0=time.time();ch={}
        for a in ([] if name=='基準' else name.split('+')):
            n,i,z=a.split(':');k=find(n,i);ch[k]=var(k,ins=S6E[z])
        J=[(q,s,w,int(g),f,45000,60) for g in GR for q,s,w in cands(g,ch) for f in (170,220)]
        R,n1=run(J,60,1_830_000_000);P={}
        for j,r,r2 in zip(J[::2],R[::2],R[1::2]):
            g=str(j[3]);r+=r2
            if g not in P or r>P[g][1]: P[g]=(j,r)
        J=[(*P[g][0][:4],f,*P[g][0][5:]) for g in GR for f in FC];R,n2=run(J,200,1_840_000_000);it=iter(R)
        Z[name]={g:{'j':P[g][0],'v':{str(f):next(it) for f in FC}} for g in GR};json.dump(Z,open(OUT,'w',encoding='utf-8'),ensure_ascii=False)
        B_=Z['基準'];p=Z[name];a=climb(p,127);b=steady(p);nw=set(ch.values());use=[g for g in GR if nw&set(p[g]['j'][0])]
        e=sorted(((sum(p[g]['v'][f]-B_[g]['v'][f] for f in ('150','180','210'))/3,g) for g in GR),reverse=True)
        print(f'{name}｜第一週 {a[0]:.1f}｜穩定 {b[0]:.1f}｜用到 {len(use)} 組｜',' '.join(f'{g}{x:+.0f}' for x,g in e[:6]),'…',' '.join(f'{g}{x:+.0f}' for x,g in e[-4:]),f'｜{n1}+{n2} {time.time()-t0:.0f}秒',flush=True)
