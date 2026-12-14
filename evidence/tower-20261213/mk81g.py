"""第 81 關：只洗馬岱城衛，前一輪較好的換卡與組合，新種子驗證。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: r for r in n}
BASE = ['card155', 'card68', 'card4', 'card152', 'card39', 'card32', 'card98', 'card140']
def sw(**m):
    L = list(BASE)
    for out, inn in m.items(): L[L.index(out)] = inn
    assert sum(K[k]['cost'] for k in L) <= 166, m
    c = [dict(K[k]['card']) for k in L]; c[0]['inscription'] = 2209
    return {'lineup': ['card82'], 'down_cards': c, 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60}
V = {'底：只洗馬岱城衛': sw(), '劉備換黃忠': sw(card4='card49'), '陳到換鮑三娘': sw(card39='card167'), '陳到換黃忠': sw(card4='card167'),
     '諸葛果換鮑三娘': sw(card39='card258'), '劉備換黃忠＋陳到換鮑三娘': sw(card4='card49', card39='card167'),
     '劉備換黃忠＋諸葛果換鮑三娘': sw(card4='card49', card39='card258'), '陳到換黃忠＋諸葛果換鮑三娘': sw(card4='card167', card39='card258')}
json.dump({'floor': 81, 'seeds': list(range(89000, 89000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
