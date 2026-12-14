"""第 81 關：銘文全照回放為底，逐一保留我原本的銘文（少洗一個），看哪些洗練可省。512 場。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
rep = json.load(open('E:/sanguo-you-ruhe-local/private/tower81-r1.json', encoding='utf-8'))['state']['players']['down']['cards']
R = [dict(c['card']) for c in rep]
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card']) for r in n}
MINE = ['card155', 'card68', 'card4', 'card152', 'card39', 'card32', 'card98', 'card140']
NAMES = ['馬岱', '魏延', '黃忠', '徐庶', '鮑三娘', '王桃', '廖化', '姜維']
M = [K[k] for k in MINE]
full = [dict(m, inscription=r['inscription']) for m, r in zip(M, R)]
def v(cards): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60}
V = {'全照回放': v(full)}
for i in (2, 3, 4, 5, 7):
    c = [dict(x) for x in full]; c[i]['inscription'] = M[i]['inscription']; V['不洗' + NAMES[i]] = v(c)
c = [dict(x) for x in full]; c[4]['inscription'] = M[4]['inscription']; c[5]['inscription'] = M[5]['inscription']; V['不洗兩花魂'] = v(c)
json.dump({'floor': 81, 'seeds': list(range(84000, 84000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
