"""第 82 關：DGAN 原陣（復生）逐張換成使用者的同名卡，找差距來源。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
rep = json.load(open('E:/sanguo-you-ruhe-local/private/tower82-r1.json', encoding='utf-8'))['state']['players']['down']['cards']
R = [dict(c['card'], skin=0) for c in rep]
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
MINE = ['card203', 'card217', 'card103', 'card51', 'card64', 'card197', 'card211', 'card123']
NM = ['許褚', '曹操', '賈詡', '司馬懿', '徐晃', '左慈', '甄姬', '青州兵']
def v(cards): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60, 'gate': 4}
V = {'DGAN原陣 復生': v(R)}
for i in range(8):
    c = [dict(x) for x in R]; c[i] = dict(K[MINE[i]]); V['換我的' + NM[i]] = v(c)
c = [dict(x) for x in R]; c[1] = dict(K['card217']); c[2] = dict(K['card103'], inscription=2203); V['換我的曹操＋我的賈詡冥陣'] = v(c)
c = [dict(x) for x in R]; c[1] = dict(K['card217']); c[2]['inscription'] = 2203; V['換我的曹操＋DGAN賈詡Lv25改冥陣'] = v(c)
json.dump({'floor': 82, 'seeds': list(range(98000, 98000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
