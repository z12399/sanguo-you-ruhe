"""第 82 關：賈詡洗神速（毒士光環早上場），冥陣放在可洗且耐打的卡（曹仁／荀彧／蔡文姬）。統率 ≤166（每洗一張五階 +2 估）。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
rep = json.load(open('E:/sanguo-you-ruhe-local/private/tower82-r1.json', encoding='utf-8'))['state']['players']['down']['cards']
R = [dict(c['card'], skin=0) for c in rep]
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
KC = {r['instance']: r['cost'] for r in n}; K = {r['instance']: dict(r['card'], skin=0) for r in n}
NM = {'card109': '曹仁', 'card71': '荀彧', 'card74': '蔡文姬', 'card58': '張郃70', 'card211': '甄姬', 'card123': '青州兵', 'card51': '司馬懿', 'card64': '徐晃'}
def lin(jx='card103', ming=None, out=None, extra_wash=0):
    L = ['card203', 'card217', jx, 'card51', 'card64', 'card197', 'card211', 'card123']
    if out: L[L.index(out)] = ming
    c = [dict(K[k]) for k in L]; c[2]['inscription'] = 2201
    cost = sum(KC[k] for k in L) + 2
    if ming and ming != 'card58': c[L.index(ming)]['inscription'] = 2203; cost += 2
    if cost > 166: return None
    return {'lineup': ['card82'], 'down_cards': c, 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60, 'gate': 4}
V = {'賈詡60神速 無冥陣': lin(), '賈詡Lv1神速 無冥陣': lin('card182')}
for ming in ('card109', 'card71', 'card74', 'card58'):
    for out in ('card211', 'card123', 'card51', 'card64'):
        V[f'賈詡神速＋{NM[ming]}{"" if ming=="card58" else "冥陣"}換{NM[out]}'] = lin(ming=ming, out=out)
c = [dict(x) for x in R]; c[1] = dict(K['card217']); c[6] = dict(K['card109'], inscription=2203)
V['DGAN 曹操換我的＋曹仁冥陣換甄姬'] = {'lineup': ['card82'], 'down_cards': c, 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60, 'gate': 4}
V = {k: x for k, x in V.items() if x}
json.dump({'floor': 82, 'seeds': list(range(99000, 99000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V), list(V))
