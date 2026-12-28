"""代天宣化：我方城牆多高才不會第 3 回合就破；並用最快上場的女性卡再試。另複驗魔董卓「宋朝養成」隊。"""
from f1 import *
FF=[x for x in cards if cid(x) in female and C(x)['card']['level']>=45]
pre=lambda x:int(CB[cid(x)].get('Pre'))-(1 if SK.get(C(x)['card']['inscription'])in('神速',) else 0)
print('最快上場：',' '.join('%s等%s'%(desc(x),CB[cid(x)].get('Pre')) for x in sorted(FF,key=pre)[:12]))
R=random.Random(9); V=[tuple(p) for p in json.loads((OUT/'f1_pop.json').read_text())][:6]
fast=sorted(FF,key=pre)[:14]
while len(V)<300:
    a=R.sample(fast,3)+R.sample(FF,5)
    if valid(KK,a): V.append((a,R.choice((3,5,8,11,2)),3))
for wall in (45000,100000,200000,400000):
    def ed(r): r['playerinfodown']['hp']=wall
    run('f2_%d'%wall,KK,V,1060000000,12,edit=ed); o=sorted(summary('f2_%d'%wall,show=False),key=lambda r:(-r['rate'],r['left']))
    print('我方城牆%d：最好勝率%.0f%%，敵方剩%.1f/12，平均第%.1f回合結束；全部%d隊共勝%d場 %s'%(wall,100*o[0]['rate'],o[0]['left'],o[0]['rnd'],len(o),sum(x['wins'] for x in o),team(o[0]['team'])),flush=True)
