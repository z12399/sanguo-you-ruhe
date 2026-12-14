"""第 83 關：全用使用者的卡的版本，比較洗與不洗（512 場）。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}; KC = {r['instance']: r['cost'] for r in n}
def mine(L, ins=None):
    c = [dict(K[k]) for k in L]
    for i, x in (ins or {}).items(): c[i]['inscription'] = x
    print(sum(KC[k] for k in L) + 2 * len(ins or {}), L)
    return {'lineup': ['card82'], 'down_cards': c, 'player_wall': 45000, 'player_level': 76, 'sid': 0, 'lvl': 0, 'gate': 0}
A2 = ['card206', 'card58', 'card150', 'card4', 'card187', 'card211', 'card16', 'card152']
A4 = ['card206', 'card61', 'card150', 'card90', 'card82', 'card187', 'card145', 'card210']
V = {'攻略22版 不洗': mine(A2), '攻略22版 黃忠洗神速': mine(A2, {3: 2201}),
     '攻略無慾版 不洗（董襲淨化5）': mine(A4), '攻略無慾版 董襲推拿4洗神速': mine(['card206', 'card220'] + A4[2:], {1: 2201}),
     '攻略無慾版 董襲＋高順洗神速': mine(['card206', 'card220'] + A4[2:], {1: 2201, 3: 2201})}
json.dump({'floor': 83, 'seeds': list(range(113000, 113000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
