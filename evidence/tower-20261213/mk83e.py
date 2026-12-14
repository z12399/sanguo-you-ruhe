"""第 83 關機制組合：核心 于吉1★Lv1重生5→董襲神速→鞠義（降臨傷害×天道兩次，鬼符偷敵卡），
其餘 5 張從降臨傷害／控場／神速候選窮舉，統率 ≤166。"""
import json, sys, itertools, xml.etree.ElementTree as ET
spec_out, ns = sys.argv[1], int(sys.argv[2])
C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
cb = {int(e.get('ID')): e.get('Name') for e in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}; KC = {r['instance']: r['cost'] for r in n}
K['card220']['inscription'] = 2201; KC['card220'] += 2
CORE = ['card206', 'card220', 'card150']
POOL = ['card71', 'card81', 'card122', 'card82', 'card90', 'card187', 'card145', 'card210', 'card152']  # 荀彧 郭嘉 文鴦 華佗 高順 陳武 童淵 南華 徐庶
V, names = {}, {}
for combo in itertools.combinations(POOL, 5):
    L = CORE + list(combo)
    if sum(KC[k] for k in L) > 166: continue
    nm = '+'.join(cb[K[k]['id']] for k in combo)
    V[nm] = {'lineup': ['card82'], 'down_cards': [dict(K[k]) for k in L], 'player_wall': 45000, 'player_level': 76, 'sid': 0, 'lvl': 0, 'gate': 0}
json.dump({'floor': 83, 'seeds': list(range(115000, 115000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
