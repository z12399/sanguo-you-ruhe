"""把金券池拉大：N 箱後的淨耗金券、元寶、花光機率（numpy 向量，每組 10 萬次）"""
import numpy as np
r=np.random.default_rng(20261225); M=100000
def run(B,N):
    g=np.full(M,B); y=np.zeros(M,int); s=np.zeros(M,int); bx=np.zeros(M,int); al=np.ones(M,bool)
    for _ in range(N):
        x=r.integers(0,29,M); g+=al*(np.select([x<6,x<8,x<9],[2,4,8],0)-1); y+=al&(x>=9)&(x<19); s+=20*(al&(x>=19)); bx+=al; al&=g>0
    return g,y,s,bx,al
print('起始,箱數｜花光｜平均淨耗券 標準差｜剩券 最差一成/中位/最好一成｜元寶平均 ±標準差｜銀券平均')
for B,N in ((10,26),(20,26),(30,26),(55,26),(20,49),(30,49),(55,49),(55,98),(55,196),(55,490)):
    g,y,s,bx,al=run(B,N); print(f'{B},{N}｜{1-al.mean():.1%}｜{(B-g).mean():.2f} {g.std():.1f}｜{np.percentile(g,[10,50,90])}｜{1000*y.mean():.0f} ±{1000*y.std():.0f}｜{s.mean():.0f}')
E=28/29;sd=(120/29-E*E)**.5
print('每箱標準差',sd,'；淨耗券的標準差＝平均時要開',(sd*29)**2,'箱；縮到平均的 20% 要',(sd*29/.2)**2,'箱')
print('29 箱＝虧 1 券、元寶',29*10/29*1000,'銀',29*10/29*20,'銅',29*20)
