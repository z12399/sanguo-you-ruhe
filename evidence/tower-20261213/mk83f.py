"""第 83 關：于吉版本比較（使用者無慾版，董襲神速）。假設卡另標。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
K['card220']['inscription'] = 2201
rep4 = [dict(c['card'], skin=0) for c in json.load(open('E:/sanguo-you-ruhe-local/private/tower83-r4.json', encoding='utf-8'))['state']['players']['down']['cards']]
REST = ['card220', 'card150', 'card90', 'card82', 'card187', 'card145', 'card210']
def v(yu): return {'lineup': ['card82'], 'down_cards': [yu] + [dict(K[k]) for k in REST], 'player_wall': 45000, 'player_level': 76, 'sid': 0, 'lvl': 0, 'gate': 0}
y5 = K['card226']
V = {'于吉1★Lv1重生5（現有）': v(dict(K['card206'])),
     '于吉5★70豪氣（現有）': v(dict(y5)),
     '假設 于吉5★70重生5': v(dict(y5, inscription=2164)),
     '假設 于吉5★Lv11重生5（同無慾）': v(dict(rep4[0])),
     '于吉2★Lv1無銘文（現有）': v(dict(K['card254']))}
json.dump({'floor': 83, 'seeds': list(range(116000, 116000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(y5, rep4[0])
