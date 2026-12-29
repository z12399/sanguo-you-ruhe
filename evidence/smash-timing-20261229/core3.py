"""拆解與高樓層。core3.py abl｜floors
abl：核心隊拿掉文鴦／于吉／董襲、文鴦換無銘文，同種子。floors：核心隊與現用隊在各樓層。"""
from core2 import *
def load(pat,key):
    O={}
    for p in glob.glob(P+pat): O.update({g:v for g,v in json.load(open(p,encoding='utf-8')).items()})
    return O
if __name__=='__main__':
    m=sys.argv[1];C=load('core2-core-180-*.json','core');Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];GS=sys.argv[2:] or sorted(C)
    if m=='abl':
        def v(t):
            drop=lambda i:tuple(k for k in t if cid(k)!=i);return [('完整',t),('拿掉文鴦',drop(38)),('拿掉董襲',drop(cid(D))),('拿掉于吉',drop(cid(Y5))),('文鴦無銘文',tuple(var(k,ins=0) if cid(k)==38 else k for k in t)),('文鴦神速',tuple(var(k,ins=2201) if cid(k)==38 else k for k in t))]
        J=[];L=[]
        for g in GS:
            t,s,w=C[g]['隊']
            for n,q in v(tuple(t)): J.append((q,s,w,int(g),180));L.append((g,n))
        R=dict(zip(L,sim(J,200,1_120_000_000)));N=[n for n,_ in v(tuple(C[GS[0]]['隊'][0]))];print('敵陣',*N)
        for g in GS: print(g,*[R[g,n] for n in N])
        print('平均',*[round(sum(R[g,n] for g in GS)/len(GS),1) for n in N])
        json.dump({g:{n:R[g,n] for n in N} for g in GS},open(P+'core3-abl.json','w',encoding='utf-8'),ensure_ascii=False)
    else:
        FL=(180,250,320,500,800);J=[(*c,int(g),F) for g in GS for c in ((tuple(C[g]['隊'][0]),*C[g]['隊'][1:]),(tuple(Z[g]['j'][0]),*Z[g]['j'][1:3])) for F in FL]
        R=iter(sim(J,100,1_130_000_000));O={g:{n:{F:next(R) for F in FL} for n in ('核心','現用')} for g in GS}
        for g in GS: print(g,'核心',list(O[g]['核心'].values()),'現用',list(O[g]['現用'].values()))
        for n in ('核心','現用'): print('平均',n,[round(sum(O[g][n][F] for g in GS)/len(GS),1) for F in FL])
        json.dump(O,open(P+'core3-floors.json','w',encoding='utf-8'),ensure_ascii=False)
