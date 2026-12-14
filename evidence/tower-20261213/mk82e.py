"""第 82 關：卡組 許褚 曹操 賈詡神速 司馬懿 曹仁冥陣 左慈Lv1 甄姬 青州兵（去掉徐晃），測曹仁、賈詡的格位。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
K['card103']['inscription'] = 2201; K['card109']['inscription'] = 2203
NM = {'card203': '許', 'card217': '操', 'card103': '詡', 'card51': '懿', 'card109': '仁', 'card197': '慈', 'card211': '甄', 'card123': '青', 'card64': '晃'}
base = ['card203', 'card217', 'card103', 'card51', 'card109', 'card197', 'card211', 'card123']
def v(L): return {'lineup': ['card82'], 'down_cards': [dict(K[k]) for k in L], 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60, 'gate': 4}
orders = [base]
for p in range(0, 4):
    L = [x for x in base if x != 'card109']; L.insert(p, 'card109'); orders.append(L)
for L0 in list(orders[1:3]):
    L = [x for x in L0 if x != 'card103']; L.insert(0, 'card103'); orders.append(L)
L = ['card203', 'card109', 'card103', 'card217', 'card51', 'card197', 'card64', 'card123']; orders.append(L)  # 去甄姬留徐晃
V = {}
for L in orders: V['順序 ' + ''.join(NM[k] for k in L)] = v(L)
json.dump({'floor': 82, 'seeds': list(range(100000, 100000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V), list(V))
