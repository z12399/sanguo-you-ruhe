"""以于吉＋董襲＋文鴦為核心組隊：核心三張的位置由「第幾回合同時上場」決定，配機制挑出的隊友。
core1.py scan 敵陣… → 初篩6場→前16各40場→存檔"""
import sys,json;sys.path.insert(0,'outputs/phone-native/inv')
from eng import *
P='outputs/phone-native/inv/'
Y5,YR=find('于吉','豪氣'),find('于吉','重生5');D,W=find('董襲','神速'),find('文鴦','七殺')
f=find;左,沙,徐,陳,鮑,甄,鞠,童,呂,龐,曹,王,李,恪,桃=f('左慈','幻化'),f('沙摩柯','冥陣'),f('徐庶','神速'),f('陳武','城主'),f('鮑三娘','緩速'),f('甄姬','悟法'),f('鞠義','衛道'),f('童淵','貪狼'),f('呂布','幻化'),f('龐德','幻化'),f('曹仁','冥陣'),f('王越','重生5'),f('李儒','修葺5'),f('諸葛恪','鬥魂'),f('王桃','神速')
SET=[(沙,左,徐,陳,鮑),(沙,左,鞠,陳,鮑),(沙,左,甄,徐),(左,鞠,徐,陳,桃),(左,鞠,甄,陳,鮑),(左,徐,甄,陳,鮑),(童,呂,左,陳,鮑),(童,曹,龐,左),(王,沙,左,陳,鮑),(沙,鞠,徐,陳,鮑),(李,沙,左,徐),(沙,左,鞠,徐),(恪,左,沙,陳,鮑),(沙,左,鞠,甄,陳),(陳,左,鞠,甄),(桃,左,鞠,徐),(陳,鞠,左,徐),(鮑,左,鞠,徐),(陳,鞠,甄,左),(恪,左,鞠,甄),(恪,鞠,左,徐)]
def build(S,rev,Y,o,p):
    """p＝核心第一張放第幾格（1 起）；董襲在 p+2，所以三張在第 p+3 回合一起上場"""
    s=list(S)[::-1] if rev else list(S);c=[[W,Y,D],[Y,W,D],[Y,D,W],[Y,D,W]][o];return tuple(s[:p-1]+c+s[p-1:])
FE={**{g:4 for g in range(200,330)}}
OS=(2,)
def cfgs(ps=(1,2,3,4,5)):
    for i,S in enumerate(SET):
        for rev in (0,1):
            for Y in (Y5,YR):
                for o in OS:
                    for p in ps:
                        if p-1<=len(S):
                            t=build(S,rev,Y,o,p)
                            if ok(t): yield (i,rev,Y,o,p),t
if __name__=='__main__':
    Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];GS=sys.argv[1:] or list(Z);t0=time.time()
    C=list(cfgs());print(len(C),'配置×',len(GS),flush=True);J=[(t,8,3,int(g),180) for g in GS for _,t in C]
    R=sim(J,6,993_000_000);n=len(C);O={}
    print('初篩',round(time.time()-t0),'秒',flush=True)
    # 時機曲線：各 p 平均（用全部隊友組合平均，不挑選）
    T={g:[round(sum(r for (c,_),r in zip(C,R[i*n:(i+1)*n]) if c[4]==p)/sum(c[4]==p for c,_ in C),1) for p in (1,2,3,4,5)] for i,g in enumerate(GS)}
    top=[(g,j) for i,g in enumerate(GS) for j in sorted(range(n),key=lambda j:-R[i*n+j])[:16]]
    V=sim([(C[j][1],8,3,int(g),180) for g,j in top]+[(*Z[g]['j'][:3],int(g),180) for g in GS],40,994_000_000)
    for i,g in enumerate(GS):
        q=sorted(((v,j) for (h,j),v in zip(top,V) if h==g),reverse=True)[:6];O[g]={'時機':T[g],'現用':V[len(top)+i],'前':[(v,C[j][0],C[j][1]) for v,j in q]}
        print(g,'三張同回合上場 p1..5 平均',T[g],'| 現用',O[g]['現用'],'| 核心隊前三',[(v,C[j][0][0],'倒' if C[j][0][1] else '正','豪氣' if C[j][0][2]==Y5 else '重生',('文于董','于文董','于董文')[C[j][0][3]],C[j][0][4]) for v,j in q[:3]],flush=True)
    json.dump(O,open(P+f'core1b-{GS[0]}.json','w',encoding='utf-8'),ensure_ascii=False);print('共',round(time.time()-t0),'秒')
