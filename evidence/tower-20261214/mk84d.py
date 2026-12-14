"""第 84 關上限測試：假設呂綺玲 5★、諸葛果 5★ 直接在牌組（比花魂召喚更早、更有利）。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
U = dict(董白='card193', 文鴛='card143', 王桃='card32', 甄姬='card211', 尚香='card192', 鮑三娘='card39', 小喬='card94', 辛憲英='card231', 諸葛果='card258')
def hyp(cid, lvl):
    c = dict(K['card193']); c.update(id=cid, stars=5, level=lvl, evolve={60: 4, 70: 5, 80: 6}[lvl], inscription=0); return c
LQ70, ZG80 = hyp(77, 70), hyp(155, 80)
m = lambda *xs: [dict(K[U[x]]) if isinstance(x, str) else x for x in xs]
def v(cards, wall=45000): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': wall, 'player_level': 76, 'sid': 11, 'lvl': 60, 'gate': 0}
V = {
 '最佳（對照）': v(m('文鴛', '董白', '王桃', '甄姬', '尚香', '鮑三娘', '小喬', '辛憲英')),
 '呂綺玲5★70 第1張': v(m(LQ70, '文鴛', '董白', '王桃', '甄姬', '尚香', '鮑三娘', '辛憲英')),
 '文鴛→呂綺玲（第2張）': v(m('文鴛', LQ70, '董白', '王桃', '甄姬', '尚香', '鮑三娘', '辛憲英')),
 '諸葛果5★80 取代小喬': v(m('文鴛', '董白', ZG80, '王桃', '甄姬', '尚香', '鮑三娘', '辛憲英')),
 '呂綺玲＋諸葛果5★ 都在': v(m('文鴛', LQ70, '董白', ZG80, '王桃', '甄姬', '鮑三娘', '辛憲英')),
 '呂綺玲＋諸葛果5★ 牆20萬': v(m('文鴛', LQ70, '董白', ZG80, '王桃', '甄姬', '鮑三娘', '辛憲英'), 200000),
}
json.dump({'floor': 84, 'seeds': list(range(160000, 160000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
