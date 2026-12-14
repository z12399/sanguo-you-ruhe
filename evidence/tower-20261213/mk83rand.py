"""第 83 關隨機陣容：A 組固定核心（于吉1★Lv1重生5、董襲神速、鞠義推拿5）其餘隨機；B 組 8 張全隨機。統率 ≤166，同名不重複，用 12/13 快照實例。"""
import json, sys, random, xml.etree.ElementTree as ET
spec_out, na, nb, ns = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
cb = {int(e.get('ID')): e.get('Name') for e in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}; KC = {r['instance']: r['cost'] for r in n}
K['card220']['inscription'] = 2201; KC['card220'] += 2
NM = {k: cb.get(c['id'], '?') for k, c in K.items()}
best = {}
for k, c in K.items():
    if c['level'] < 60 and k != 'card206': continue
    key = (NM[k], c['inscription'])
    if key not in best or (c['stars'], c['level']) > (K[best[key]]['stars'], K[best[key]]['level']): best[key] = k
pool = list(best.values())
rng = random.Random(83)
def fill(core, size):
    for _ in range(2000):
        L = list(core); names = {NM[k] for k in L}
        cand = [k for k in pool if NM[k] not in names]; rng.shuffle(cand)
        for k in cand:
            if len(L) == size: break
            if NM[k] in {NM[x] for x in L}: continue
            if sum(KC[x] for x in L) + KC[k] <= 166: L.append(k)
        if len(L) == size: return L
CORE = ['card206', 'card220', 'card150']
V, meta = {}, {}
for i in range(na):
    L = fill(CORE, 8); rng.shuffle(L); V[f'A{i:03d}'] = L
for i in range(nb):
    V[f'B{i:03d}'] = fill([], 8)
spec = {'floor': 83, 'seeds': list(range(114000, 114000 + ns)), 'player_wall': 45000, 'enemy_gate': 5,
        'variants': {k: {'lineup': ['card82'], 'down_cards': [dict(K[x]) for x in L], 'player_wall': 45000, 'player_level': 76, 'sid': 0, 'lvl': 0, 'gate': 0} for k, L in V.items()}}
json.dump(spec, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({k: [(x, NM[x], K[x]['stars'], K[x]['level']) for x in L] for k, L in V.items()}, open(spec_out.replace('.json', '-names.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(pool), len(V))
