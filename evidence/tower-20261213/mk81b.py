"""第 81 關第二輪：以「我的＋馬岱城衛」為底，試城衛第二張、其他回放銘文、兵法淨化。256 場。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card']) for r in n}
MINE = ['card155', 'card68', 'card4', 'card152', 'card39', 'card32', 'card98', 'card140']  # 馬岱 魏延 黃忠 徐庶 鮑三娘 王桃 廖化 姜維
INS = {'城衛': 2209, '天罡': 2207, '神速': 2201, '重生5': 2164, '花魂': 1998, '還魂': 2208, '重生4': 2163}
def lin(**ch):
    c = [dict(K[k]) for k in MINE]; c[0]['inscription'] = INS['城衛']
    for i, name in ch.items(): c[int(i[1:])]['inscription'] = INS[name]
    return c
def v(cards, sid=8): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': 45000, 'player_level': 76, 'sid': sid, 'lvl': 60}
V = {'馬岱城衛': v(lin()), '馬岱城衛_淨化': v(lin(), 11),
     '＋魏延城衛': v(lin(i1='城衛')), '＋黃忠城衛': v(lin(i2='城衛')), '＋徐庶城衛': v(lin(i3='城衛')),
     '＋廖化城衛': v(lin(i6='城衛')), '＋姜維城衛': v(lin(i7='城衛')),
     '＋姜維重生4': v(lin(i7='重生4')), '＋王桃花魂': v(lin(i5='花魂')), '＋徐庶重生5': v(lin(i3='重生5')),
     '＋黃忠神速(原樣斬殺→神速)': v(lin(i2='神速'))}
json.dump({'floor': 81, 'seeds': list(range(81500, 81500 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
