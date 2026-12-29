import sys, copy
from real import *
def mod(plv=None, **kw):
    """kw: 卡名=(星,等級,銘文) 換掉第 5 名那格"""
    s=real(5,int(kw.pop('gate',3)),kw.pop('st',None))
    if plv: s['level']=plv
    for i,x in enumerate(s['cards']):
        n=G.NAME[x['id']]
        if n in kw: st,lv,ins=kw[n]; s['cards'][i]=card(x['id'],st,lv,ins_id(ins))
    return s
V={'原隊 復生3':mod(),'復生4':mod(gate=4),'復生5':mod(gate=5),'雷暴3':mod(st='雷暴'),'玩家76級':mod(76),'夏侯霸 無貪狼':mod(夏侯霸=(4,80,'')),'夏侯霸 1★70 無':mod(夏侯霸=(1,70,'')),'夏侯霸 1★70 貪狼':mod(夏侯霸=(1,70,'貪狼')),
 '華雄 70 豪氣':mod(華雄=(4,70,'豪氣')),'鍾會 血咒1':mod(鍾會=(4,70,'血咒1')),'王悅 4★ 豪氣':mod(王悅=(4,70,'豪氣')),'王悅 4★ 麒麟':mod(王悅=(4,70,'麒麟')),'曹沖 藍瞳':mod(曹衝=(4,70,'藍瞳')),'曹沖 鬥魂':mod(曹衝=(4,70,'鬥魂')),'張讓 花魂':mod(張讓=(4,70,'花魂')),
 '元姬 無':mod(王元姬=(4,60,'')),'鮑 緩速':mod(鮑三娘=(4,70,'緩速')),'鮑 無':mod(鮑三娘=(4,70,'')),
 '全換你的':mod(76,夏侯霸=(1,70,''),華雄=(4,70,'豪氣'),王悅=(4,70,'豪氣'),曹衝=(4,70,'藍瞳'),鮑三娘=(4,70,'緩速')),
 '你的＋斬殺麒麟還魂':mod(76,夏侯霸=(1,70,''),華雄=(4,70,'豪氣'),王悅=(4,70,'麒麟'),曹衝=(4,70,'藍瞳'))}
D=[1,2,3,4,5,6,9]; n=40; J=[(a,real(d),'arena') for a in V.values() for d in D]; R=run(J,n,965_000_000,'r9',procs=6)
print(' '*18,' '.join('%3d'%d for d in D))
for i,k in enumerate(V): print('%-16s'%k,' '.join('%3.0f'%(R[i*len(D)+j]['win']/n*100) for j in range(len(D))))
