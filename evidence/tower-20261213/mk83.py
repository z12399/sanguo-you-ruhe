"""第 83 關（陳到，不裝備兵法獲勝）：四份攻略重現＋使用者同名卡替換。sid=0 等於不帶兵法。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
P = 'E:/sanguo-you-ruhe-local/private/tower83-r%d.json'
REP = {i: [dict(c['card'], skin=0) for c in json.load(open(P % i, encoding='utf-8'))['state']['players']['down']['cards']] for i in (1, 2, 3, 4)}
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}; KC = {r['instance']: r['cost'] for r in n}
def v(cards): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': 45000, 'player_level': 76, 'sid': 0, 'lvl': 0, 'gate': 0}
def mine(L, ins=None):
    c = [dict(K[k]) for k in L]
    for i, x in (ins or {}).items(): c[i]['inscription'] = x
    return v(c), sum(KC[k] for k in L) + 2 * len(ins or {})
V = {'攻略1 DGAN': v(REP[1]), '攻略2 22': v(REP[2]), '攻略3 仁義雙劍': v(REP[3]), '攻略4 無慾': v(REP[4])}
# 攻略1 對應：于吉 董襲 鞠義 陳宮 王越 張郃 徐庶
A1 = ['card206', 'card61', 'card150', 'card116', 'card189', 'card58', 'card152']
for nm, L, ins in [('我的 攻略1版（董襲淨化5）', A1, None),
                   ('我的 攻略1版 董襲推拿4洗神速', ['card206', 'card220', 'card150', 'card116', 'card189', 'card58', 'card152'], {1: 2201}),
                   ('我的 攻略1版 于吉5★70豪氣', ['card226'] + A1[1:], None),
                   ('我的 攻略4版', ['card206', 'card61', 'card150', 'card90', 'card82', 'card187', 'card145', 'card210'], None),
                   ('我的 攻略4版 董襲洗神速', ['card206', 'card220', 'card150', 'card90', 'card82', 'card187', 'card145', 'card210'], {1: 2201})]:
    x, cost = mine(L, ins); print(nm, cost); V[nm] = x
for i in (1, 4):  # 攻略陣容逐張換成我的卡
    pass
json.dump({'floor': 83, 'seeds': list(range(110000, 110000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
