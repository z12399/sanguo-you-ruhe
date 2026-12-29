"""核心隊細修：從初篩前幾名出發，換兵法／首放、相鄰換位、換一個隊友、文鴦銘文；逐輪加場數；全新種子 400 場對現用隊。
core2.py 敵陣…"""
from core1 import *
import glob
SID=[1,3,4,5,7,8,9,11]
POOL_=[*(() if os.environ.get('MODE','core')=='core' else (D,Y5,YR)),沙,左,徐,陳,鮑,甄,鞠,童,呂,龐,曹,王,李,恪,桃,f('張郃','勇氣5'),f('陳武','神速'),f('龐統','還魂'),f('小喬','神速'),f('華佗','冥陣')]
nm=lambda t:'、'.join(f"{get(k)['tw']}{get(k)['card']['stars']}★（{get(k)['ins_tw']}）" for k in t)
MODE=os.environ.get('MODE','core')  # core＝必含于吉董襲文鴦；no＝不含文鴦（同樣的搜尋量，公平對照）
LOCK={38,cid(Y5),cid(D)} if MODE=='core' else set()
core=lambda t:LOCK<=set(map(cid,t)) and (MODE=='core' or 38 not in set(map(cid,t)))
def near(c):
    t,s,w=c;o=[]
    for a in SID:
        for b in (3,4,5): o.append((t,a,b))
    for i in range(len(t)):
        for j in range(i+1,len(t)):
            q=list(t);q[i],q[j]=q[j],q[i];o.append((tuple(q),s,w))
        if cid(t[i]) in LOCK: continue
        o.append((t[:i]+t[i+1:],s,w))
        for k in POOL_:
            q=t[:i]+(k,)+t[i+1:]
            if ok(q): o.append((q,s,w))
    if len(t)<8:
        for k in POOL_:
            for i in (0,len(t)//2,len(t)):
                q=t[:i]+(k,)+t[i:]
                if ok(q): o.append((q,s,w))
    y=([k for k in t if cid(k)==cid(Y5)] or [None])[0];q=tuple((YR if y==Y5 else Y5) if k==y else k for k in t);o.append((q,s,w))
    return [x for x in dict.fromkeys(o) if core(x[0])]
def rnd(H,n,sd,F):
    J=[(c[0],c[1],c[2],int(g),F) for g in H for c in H[g]];R=iter(sim(J,n,sd));return {g:sorted(((next(R),c) for c in H[g]),key=lambda x:-x[0]) for g in H}
if __name__=='__main__':
    F=int(os.environ.get('FL','180'));RD=int(os.environ.get('RD','3'));Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];GS=sys.argv[1:];C1={}
    for p in glob.glob(P+'core1-*.json')+glob.glob(P+'core1b-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): C1.setdefault(g,[]).extend(v['前'])
    C1={g:{'前':sorted({tuple(x[2]):x for x in v}.values(),key=lambda x:-x[0])} for g,v in C1.items()}
    cur={g:[(tuple(x[2]),8,3) for x in C1[g]['前'][:4]] if MODE=='core' else [(tuple(Z[g]['j'][0]),*Z[g]['j'][1:3])] for g in GS}
    if MODE!='core': cur={g:v if core(v[0][0]) else [(tuple(k for k in v[0][0] if cid(k)!=38),*v[0][1:])] for g,v in cur.items()}
    t0=time.time();sd=1_010_000_000+F*1000
    for r in range(RD):
        H={g:list(dict.fromkeys(cur[g]+[y for c in cur[g][:3] for y in near(c)])) for g in GS}
        a=rnd(H,8,sd+r*100_000,F);b=rnd({g:[c for _,c in a[g][:24]]+cur[g][:1] for g in GS},40,sd+r*100_000+20_000,F);c=rnd({g:[c for _,c in b[g][:6]] for g in GS},150,sd+r*100_000+40_000,F)
        cur={g:[x for _,x in c[g][:4]] for g in GS};print('輪',r,round(time.time()-t0),'秒',{g:c[g][0][0] for g in GS},flush=True)
    V=sim([(*cur[g][0],int(g),F) for g in GS]+[(*Z[g]['j'][:3],int(g),F) for g in GS],400,1_099_000_000+F*1000);O={}
    for i,g in enumerate(GS):
        O[g]={MODE:V[i],'現用':V[len(GS)+i],'隊':cur[g][0]};print(g,MODE,'隊',V[i],'現用',V[len(GS)+i],cur[g][0][1:],cost(cur[g][0][0]),nm(cur[g][0][0]),flush=True)
    json.dump(O,open(P+f'core2-{MODE}-{F}-{GS[0]}.json','w',encoding='utf-8'),ensure_ascii=False);print('共',round(time.time()-t0),'秒')
