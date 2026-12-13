"""第 79 關：用 12/13 重讀的持卡（down_cards 直接帶卡），仿照攻略回放的低等級于吉／左慈思路產生變體。"""
import json, sys
CAP = 166
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: r for r in n}
def card(k): return dict(K[k]['card'])
def cost(L): return sum(K[k]['cost'] for k in L)
core = ['card206', 'card143', 'card211', 'card197', 'card191']   # 于吉1★Lv1、文鴛、甄姬、左慈1★Lv1、呂布
V = {}
def add(name, L, sid=8):
    if cost(L) <= CAP: V[name] = {'lineup': ['card82'], 'down_cards': [card(k) for k in L], 'player_wall': 45000, 'player_level': 76, 'sid': sid, 'keys': L, 'cost': cost(L)}
add('仿攻略_貂蟬悟法', core + ['card60'])
add('仿攻略_貂蟬神速', core + ['card208'])
add('仿攻略_貂蟬豪氣', core + ['card221'])
add('仿攻略_貂蟬悟法_淨化', core + ['card60'], 11)
add('仿攻略_左慈換3星70', ['card206', 'card143', 'card211', 'card229', 'card191', 'card60'])
add('仿攻略_于吉換5星70', ['card226', 'card143', 'card211', 'card197', 'card191', 'card60'])
add('仿攻略_加華佗冥陣', core + ['card60', 'card82'] if 'card82' in K else core + ['card60'])
add('仿攻略_加于吉2星Lv1', core + ['card60', 'card254'])
json.dump({'floor': 79, 'seeds': list(range(31000, 31000 + int(sys.argv[2]))), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
for k, v in V.items(): print(k, v['cost'])
