"""第 81 關驗證：前三輪較好的候選，換新種子各 512 場。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
rep = json.load(open('E:/sanguo-you-ruhe-local/private/tower81-r1.json', encoding='utf-8'))['state']['players']['down']['cards']
R = [dict(c['card']) for c in rep]
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card']) for r in n}
MINE = ['card155', 'card68', 'card4', 'card152', 'card39', 'card32', 'card98', 'card140']
def lin(ch):
    c = [dict(K[k]) for k in MINE]; c[0]['inscription'] = 2209
    for i, ins in ch.items(): c[i]['inscription'] = ins
    return c
def v(cards): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60}
V = {'回放原陣': v(R), '馬岱城衛': v(lin({})), '馬岱城衛＋鮑三娘城主': v(lin({4: 2206})),
     '馬岱城衛＋徐庶重生5': v(lin({3: 2164})), '馬岱城衛＋鮑三娘城主＋徐庶重生5': v(lin({4: 2206, 3: 2164})),
     '我的＋銘文全照回放': v([dict(m, inscription=r['inscription']) for m, r in zip([K[k] for k in MINE], R)])}
json.dump({'floor': 81, 'seeds': list(range(83000, 83000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
