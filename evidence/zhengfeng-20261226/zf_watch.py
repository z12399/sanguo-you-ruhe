"""爭鋒陣亡監測。以準備畫面當樣板認場上卡；手牌、敵方只數格子。
dead = 上過場但現在不在場的卡 − 回到手牌的張數（手牌張數 − 還沒上過場的張數）。龐德、左慈（幻化）不算。
大退條件：連續 2 張確定有人死，且（敵方剩 ≤1 張且南華不在場）或（整隊沒有南華：連續 3 張）。
敵方從沒超過 2 張的單王關（例：魏 23 魔*董卓）不套用第一條，王血厚、南華來得及救。
勝利橫幅出現後大退無效（12/26 魏 21 實測仍算過關）。"""
import numpy as np
from PIL import Image
D='E:/sanguo-you-ruhe-local/shots-20261211/'
PX=[57,165,274,382]; PY=[366,527]; FX=[5,112,219,325,432]
arr=lambda im: np.asarray(im.convert('RGB')).astype(float)
def reg(a,x,y): return a[y+40:y+110,x+18:x+78]
def nc(a,b):
    a=a-a.mean(); b=b-b.mean(); return (a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9)
GHOST=np.load(D+'zf/ghost_lubu.npy')
def banner(im):  # 結束橫幅：兩排卡之間變成紅黑色
    a=arr(im)[436:458]; c=a[:,215:325].mean((0,1)); e=a[:,2:40].mean()
    return (c[0]>90 and c[1]<70 and c[2]<60) or e<22
class Watch:
    def __init__(s,prep,names):
        P=arr(prep); s.T={}
        slots=[i for i in range(8) if reg(P,PX[i%4],PY[i//4]).std()>35]
        assert len(slots)==len(names),(slots,names)
        for i,n in zip(slots,names): s.T[n]=reg(P,PX[i%4],PY[i//4])
        s.names=names; s.seen=set(); s.bad=0; s.last=set(); s.over=False; s.emax=0
    def read(s,im):
        F=arr(im); field=set(); unknown=0
        for x in FX:
            r=reg(F,x,467)
            sc={n:max(nc(reg(F,x+dx,467+dy),t) for dx in(-1,0,1) for dy in(-1,0,1)) for n,t in {**s.T,'幻影':GHOST}.items()}
            n=max(sc,key=sc.get)
            if sc[n]>0.7:
                if n!='幻影': field.add(n)
            elif r.mean()>55: unknown+=1
        hand=sum(F[656:694,57+74*k+5:57+74*k+55].std()>45 for k in range(5))
        enemy=sum(F[205:260,57+74*k+5:57+74*k+55].std()>45 for k in range(5))+sum(F[300:380,x+15:x+90].mean()>55 for x in FX)
        return field,unknown,hand,enemy
    def step(s,im):
        """回傳 (是否該大退, 說明)。只能餵戰鬥中的亮畫面。"""
        if s.over or banner(im): s.over=True; s.bad=0; return False,'勝負橫幅，停止判斷'
        field,unk,hand,enemy=s.read(im); s.seen|=field; s.emax=max(s.emax,enemy)
        jump=len(s.last-field)>=2; s.last=field  # 一次消失兩張以上多半是特效或遮擋，這張不算
        gone=s.seen-field; back=max(0,hand-len(set(s.names)-s.seen-{'龐德'}))  # 龐德常同回合被吞、從沒被看到上場，不算在手牌
        sus=gone-{'龐德','左慈'}; n=len(gone)-back-unk-len(gone&{'龐德','左慈'})
        dead=n>0 and bool(sus)
        s.bad=(s.bad if jump else s.bad+1) if dead else 0
        nh='南華' in s.names
        quit=(s.bad>=2 and s.emax>=3 and enemy<=1 and '南華' not in field) or (not nh and s.bad>=3)
        return quit,f'場{"".join(x[0] for x in s.names if x in field)} 不明{unk} 手{hand} 敵{enemy}'+(f' 疑死{"、".join(sus)}×{s.bad}' if dead else '')
