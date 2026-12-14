"""第 81 關：只洗馬岱城衛，其餘用持有蜀國卡原銘文。機制候選逐一替換鮑三娘／王桃／黃忠／姜維。統率上限 166。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: r for r in n}
BASE = ['card155', 'card68', 'card4', 'card152', 'card39', 'card32', 'card98', 'card140']
NAMES = {'card155': '馬岱', 'card68': '魏延', 'card4': '黃忠', 'card152': '徐庶', 'card39': '鮑三娘', 'card32': '王桃', 'card98': '廖化', 'card140': '姜維'}
CAND = {'card160': '法正', 'card175': '司馬徽', 'card49': '劉備', 'card167': '陳到', 'card258': '諸葛果', 'card223': '王平',
        'card143': '文鴦', 'card50': '趙雲', 'card38': '諸葛亮', 'card44': '嚴顏', 'card48': '張飛'}
def cards(L):
    c = [dict(K[k]['card']) for k in L]; c[0]['inscription'] = 2209; return c
def v(L): return {'lineup': ['card82'], 'down_cards': cards(L), 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60}
cost = lambda L: sum(K[k]['cost'] for k in L)
V = {'底：只洗馬岱城衛': v(BASE)}
for out in ('card39', 'card32', 'card4', 'card140'):
    for k, nm in CAND.items():
        L = [k if x == out else x for x in BASE]
        if cost(L) <= 166: V[f'{nm}換{NAMES[out]}'] = v(L)
json.dump({'floor': 81, 'seeds': list(range(88200, 88200 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
