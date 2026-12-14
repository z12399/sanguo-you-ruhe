"""第 83 關：攻略2（22）、攻略4（無慾）逐張換成使用者的卡，找出拖累的卡。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
P = 'E:/sanguo-you-ruhe-local/private/tower83-r%d.json'
REP = {i: [dict(c['card'], skin=0) for c in json.load(open(P % i, encoding='utf-8'))['state']['players']['down']['cards']] for i in (2, 4)}
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
def v(cards): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': 45000, 'player_level': 76, 'sid': 0, 'lvl': 0, 'gate': 0}
SW = {2: [(0, 'card206', '于吉1★Lv1重生5'), (0, 'card226', '于吉5★70豪氣'), (2, 'card150', '鞠義推拿5'), (3, 'card4', '黃忠斬殺5'), (6, 'card16', '糜竺2★Lv1'), (7, 'card152', '徐庶神速')],
      4: [(0, 'card206', '于吉1★Lv1重生5'), (1, 'card220', '董襲推拿4'), (2, 'card150', '鞠義推拿5'), (3, 'card90', '高順巫蠱4'), (4, 'card82', '華佗冥陣'), (5, 'card187', '陳武70'), (7, 'card210', '南華豪氣')]}
V = {}
for i in (2, 4):
    V[f'攻略{i} 原陣'] = v(REP[i])
    for slot, k, nm in SW[i]:
        c = [dict(x) for x in REP[i]]; c[slot] = dict(K[k]); V[f'攻略{i} 換{nm}'] = v(c)
json.dump({'floor': 83, 'seeds': list(range(112000, 112000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
