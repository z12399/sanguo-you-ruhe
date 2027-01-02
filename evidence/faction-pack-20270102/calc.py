"""勢力包、抽卡累積獎勵、寶庫這盤的帳（2027-01-02）。輸入：本期卡池權重（唯讀讀取）、畫面讀到的進度與元寶。"""
import json,sys
from math import comb
P=json.load(open(sys.argv[1],encoding='utf8'));PROG,YB=263200,5311
O={x['offer_index']:x for x in P['offers']}
print('## 每 1 萬元寶的整卡期望（勢力包 500 元寶 10 張）')
for i,pick in ((5,['左慈','王悅','甄姬','許褚','關索','馬岱']),(6,['宋朝','南華','董白','童淵'])):
    w={c['name']:c['pct'] for c in O[i]['cards']};S=sum(c['pct'] for c in O[i]['cards'] if c['rare']==4)
    print(O[i]['title'],f'S 卡 {S*2:.1f} 張；',' '.join(f"{n} {w.get(n,0)*2:.3f}" for n in pick))
LZ={c['name']:c['pct'] for c in O[5]['cards']}['左慈']/100*10/500
M=[(28,'紅瞳!'),(30,'藍瞳!'),(32,'王越魂20'),(34,'幻化!'),(36,'左慈魂20'),(38,'麒麟!'),(40,'于吉魂20'),(42,'鬥魂!'),(44,'宋朝魂20'),(46,'七殺!'),(48,'王平魂20'),(50,'貪狼!'),(52,'法正魂20'),(54,'深淵!'),(56,'董白魂20'),(58,'衛道!'),(60,'諸葛恪魂20'),(62,'魅影!'),(64,'辛憲英魂20'),(66,'魏緣!'),(68,'龐德魂20'),(140,'劍魂!')]
print('\n## 里程碑：還差、每週 3,300～5,200 元寶全投要幾週、全買魏蜀包順便抽到左慈整卡')
for k,n in M:
    d=k*10000-PROG;print(f'{k:>4} 萬 {n:<7} 差 {d:>7,}  {d/5200:5.1f}～{d/3300:5.1f} 週  左慈 {d*LZ:.2f} 張')
print('\n## 寶庫這盤：每轉 600，抽到就收、放棄的格子消失，等權假設')
def hit(k,n=12,r=YB//600):
    miss=comb(n-k,r)/comb(n,r) if r<=n-k else 0
    e=sum((comb(n-k,j)/comb(n,j) if j<=n-k else 0) for j in range(r));return 1-miss,e*600
for k in (1,2,3): a,e=hit(k);print(f'願意收 {k} 格：最多 {YB//600} 轉，中 {a:.1%}，平均花 {e:,.0f}；不限轉數平均 {13/(k+1)*600:,.0f}')
