"""闖天關複驗：初篩每組最好的 2 個擺法，用新種子比各銘文。參數同 s1。"""
from hh import *
import glob
ALT={'盧植':['幻化','無','假死5','淨化5','豪氣','冥陣'],'法正':['幻化','無','藍瞳','假死5'],'沙摩柯':['幻化','悟法','冥陣','無','假死5']}
if __name__=='__main__':
    for spec in sys.argv[1:]:
        n,s,l,i=spec.split(',');D=json.load(open(f's1-{spec}.json',encoding='utf8'));K={}
        for q in glob.glob(f's1-{n},{s},{l},*.json'):
            if q!=f's1-{spec}.json':
                i2=q[3:-5].split(',')[3];mk(n,int(s),int(l),i2)
                for g2,v2 in json.load(open(q,encoding='utf8')).items(): D[g2]=[D[g2][0],*D[g2][1:],*v2[1:]]
        for a in ALT[n]:
            try: K[a]=mk(n,int(s),int(l),a)
            except AssertionError as e: print('不能裝',a)
        J=[];L=[]
        for g,v in D.items():
            z=sorted(v[1:],key=lambda x:-x[0])
            if not z or z[0][0]<v[0][0]+3: continue
            J.append(v[0][3]);L.append((g,'原隊',None,None))
            seen=[]
            for r,c,p,j in z:
                if (c,p) in seen or len(seen)==2: continue
                seen.append((c,p));old=j[0][p-1]
                for a,k in K.items(): J.append([[k if x==old else x for x in j[0]],*j[1:]]);L.append((g,a,c,p))
        R=batch([tuple(j) for j in J],200,1300_000_000,f'hh-s2-{os.getpid()}');o={}
        for x,r in zip(L,R): o.setdefault(x[0],{}).setdefault((x[2],x[3]),{})[x[1]]=r
        print('##',spec)
        for g,q in o.items():
            b=q.pop((None,None))['原隊'];print(g,f'原{b:.0f}',end='')
            for (c,p),m in q.items(): print(f'｜{c}→{p}:',' '.join(f'{a}{r:.0f}' for a,r in sorted(m.items(),key=lambda x:-x[1])),end='')
            print(flush=True)
        json.dump([[*x,r] for x,r in zip(L,R)],open(f's2-{spec}.json','w'),ensure_ascii=False)
