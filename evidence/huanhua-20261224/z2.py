"""爭鋒複驗：各關取初篩最好的擺法（每張卡×銘文各 2 個），新種子 256 場。"""
from zf import *
import glob
if __name__=='__main__':
    P={'盧植':['幻化','無','淨化5'],'諸葛亮':['幻化','無','悟法'],'法正':['幻化','無','悟法','藍瞳'],'馬騰':['幻化','淨化5','無'],'沙摩柯':['幻化','悟法','冥陣','無']}
    J=[];L=[];lvs=[('蜀',32),('蜀',34),('蜀',35),('蜀',36),('吴',30)];base=None
    for f in sorted(glob.glob('z1-*.json')):
        spec=f[3:-5];n,s,l,i=spec.split(',');D=json.load(open(f,encoding='utf8'));mk(n,int(s),int(l),i)
        for lv in lvs:
            v=D.get(str(lv))
            if not v: continue
            if ('原隊',lv) not in [(x[0],x[3]) for x in L]: J.append((v[0][4][0],11,3,lv));L.append(('原隊','','',lv))
            top=sorted(v[1:],key=lambda x:-x[0])[:2]
            for r,_,c,p,j in top:
                for a in P[n]:
                    try:k=mk(n,int(s),int(l),a)
                    except AssertionError: continue
                    q=[k if x==p-1 else y for x,y in enumerate(j[0])]
                    if ok(q) and (q,11,3,lv) not in J: J.append((q,11,3,lv));L.append((n,a,f'{c}→{p}',lv))
    R=bz(J,256,2_000_000,'hhzf2-%d'%os.getpid());o={}
    for x,r in zip(L,R): o.setdefault(x[3],[]).append((round(r[0],1),*x[:3]))
    for lv,v in o.items():
        print('##',lv,LV[lv]['name'],'原隊',next(x[0] for x in v if x[1]=='原隊'))
        for n in P: print('  ',n,'｜'.join(f'{r}{a}({c})' for r,m,a,c in sorted(v,reverse=True) if m==n)[:330],flush=True)
    json.dump([[*x[:3],list(x[3]),j[0],r] for x,j,r in zip(L,J,R)],open('z2.json','w'),ensure_ascii=False)
