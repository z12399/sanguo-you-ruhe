"""高關上限：從現有高關核心出發，只換入「效果跟著敵人數值走」的卡（5★70，五六階銘文），在第 F 關對 300～320 組平均。逐輪：全鄰居2場→前60 10場→前12 40場。deep.py F 輪數 起始檔"""
from full import *
from nc import can
from sev import S7
import random
GH=[str(i) for i in range(300,321)]
NM={}
for l in open('outputs/phone-native/inv/cards5.txt',encoding='utf-8'):
    a=l.split('｜')
    if a[0].isdigit(): NM[a[1]]=(int(a[0]),int(a[3]))
POOLN='凌操 沮授 徐芸 荀彧 伏皇后 黃承彥 關平 鄧艾 法正 賈詡 貂蟬 張仲景 張寧 曹彰 田豐 曹節 朱然 孫魯育 呂綺玲 黃舞蝶 郝昭 賀齊 曹植 沙摩柯 左慈 于吉 鞠義 董襲 甄姬 徐庶 陳武 王越 南華 曹仁 文鴦 呂布 張溫 戲志才 周處 諸葛果 關索 魯肅 李儒 鮑三娘 郭嘉 廖化 臧霸'.split()
INS={'神速':2201,'重生5':2164,'冥陣':2203,'豪氣':2200,'幻化!':2241}
FIX={'沙摩柯':[2203,2200],'鞠義':[2300+1,2208],'左慈':[2241,2201],'甄姬':[2203,2201],'陳武':[2201,2203]}
FIX['鞠義'][0]=S7['合道']
def opt(n):
    i,s=NM[n];o=[]
    for z in FIX.get(n,[2201,2164,2203,2200,2241]):
        if can(i,s,z): o.append(new(i,z,70,s))
    return o[:2] if n in FIX else o[:3]
CAP=200
def seed():
    own=lambda n:opt(n)[0];g=lambda n,z:new(NM[n][0],z,70,NM[n][1])
    A=[g('于吉',2164),own('沙摩柯'),own('左慈'),own('董襲'),own('鞠義'),own('甄姬'),own('徐庶'),own('陳武')]
    B_=[own('沙摩柯'),g('于吉',2200),own('鞠義'),own('董襲'),own('左慈'),own('徐庶'),own('甄姬'),own('呂布')]
    return [[tuple(A),8,3],[tuple(B_),8,3]]
def ev(T,F,n,sd,GG=GH):
    J=[(t,s,w,int(g),F,45000,60) for t,s,w in T for g in GG];R=sim(J,n,sd,CAP);k=len(GG)
    return [(sum(R[i*k:(i+1)*k])/k,T[i],R[i*k:(i+1)*k]) for i in range(len(T))]
nmz=lambda t:'、'.join(f"{get(k)['tw']}[{G.INS_NAME.get(get(k)['card']['inscription'],'?')}]" for k in t)
if __name__=='__main__':
    F,RD,OUTF=int(sys.argv[1]),int(sys.argv[2]),'outputs/phone-native/inv/'+sys.argv[3];cur=[[tuple(t),s,w] for t,s,w in json.load(open(OUTF))] if os.path.exists(OUTF) else seed()
    for r,t,_ in ev(cur,F,20,1_400_000_000): print('起點',round(r,1),nmz(t[0]),t[1:],flush=True)
    P_=[k for n in POOLN if n in NM for k in opt(n)];print(len(P_),'候選',flush=True)
    for rd in range(RD):
        t0=time.time();S={}
        for t,s,w in cur:
            for k in P_:
                for i in range(len(t)):
                    q=list(t);same=[j for j,x in enumerate(t) if cid(x)==cid(k)]
                    if same and same[0]!=i: q.pop(same[0]);q.insert(i,k)
                    else: q[i]=k
                    q=tuple(q)
                    if ok(q,CAP) and q!=t: S[(q,s,w)]=1
            for s2,w2 in ((8,3),(8,4),(8,5),(1,3),(16,3),(13,3),(14,3),(15,3),(5,3),(7,3),(12,3),(9,3)): S[(t,s2,w2)]=1
        L=list(S);random.Random(rd).shuffle(L);L=L[:900];g8=random.Random(rd).sample(GH,12);sd=1_410_000_000+F*1000+rd*100_000
        a=sorted(ev(L,F,2,sd,g8),key=lambda x:-x[0])[:60];b=sorted(ev([list(x[1]) for x in a],F,8,sd+20000),key=lambda x:-x[0])[:10]
        c=sorted(ev([list(x[1]) for x in b]+cur,F,30,sd+40000),key=lambda x:-x[0]);cur=[list(x[1]) for x in c[:3]]
        json.dump(cur,open(OUTF,'w'))
        print(f'輪{rd} {time.time()-t0:.0f}秒',flush=True)
        for r,t,v in c[:3]: print('  ',round(r,1),nmz(t[0]),t[1:],'統率',cost(t[0]),flush=True)
