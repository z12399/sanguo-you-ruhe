"""第 81 關第三輪：馬岱城衛為底，城主（代替城牆受傷、減傷 40%）輪流放在其他卡；也試兩張城主。256 場。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card']) for r in n}
MINE = ['card155', 'card68', 'card4', 'card152', 'card39', 'card32', 'card98', 'card140']
NAMES = ['馬岱', '魏延', '黃忠', '徐庶', '鮑三娘', '王桃', '廖化', '姜維']
def lin(*idx):
    c = [dict(K[k]) for k in MINE]; c[0]['inscription'] = 2209
    for i in idx: c[i]['inscription'] = 2206
    return c
def v(cards): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60}
V = {'馬岱城衛': v(lin())}
for i in range(1, 8): V['＋' + NAMES[i] + '城主'] = v(lin(i))
V['＋魏延黃忠城主'] = v(lin(1, 2)); V['＋魏延姜維城主'] = v(lin(1, 7))
json.dump({'floor': 81, 'seeds': list(range(82000, 82000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
