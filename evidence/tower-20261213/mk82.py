"""第 82 關（童淵、8 張魏國、敵淨化；敵方張繡涅槃、左慈新生、南華授業會復活，趙雲左慈帶冥陣）。
以攻略 DGAN 陣容（許褚 曹操 賈詡 司馬懿 徐晃 左慈 甄姬 青州兵）換成使用者持有卡；賈詡（推拿4，非五階）可洗冥陣。統率 ≤166（洗五階 +2 估）。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: r for r in n}
NM = {'card203': '許褚', 'card217': '曹操', 'card103': '賈詡', 'card51': '司馬懿', 'card64': '徐晃', 'card229': '左慈', 'card211': '甄姬', 'card123': '青州兵',
      'card58': '張郃70', 'card159': '張郃60', 'card109': '曹仁', 'card81': '郭嘉', 'card114': '典韋'}
BASE = ['card203', 'card217', 'card103', 'card51', 'card64', 'card229', 'card211', 'card123']
def v(L, ming=None, sid=8, gate=4):
    c = [dict(K[k]['card'], skin=0) for k in L]; cost = sum(K[k]['cost'] for k in L)
    if ming: c[L.index(ming)]['inscription'] = 2203; cost += 2
    return None if cost > 166 else {'lineup': ['card82'], 'down_cards': c, 'player_wall': 45000, 'player_level': 76, 'sid': sid, 'lvl': 60, 'gate': gate}
def sw(out, inn): return [inn if x == out else x for x in BASE]
V = {'DGAN照抄（原銘文）復生': v(BASE), 'DGAN照抄 淨化': v(BASE, sid=11),
     '賈詡冥陣 復生': v(BASE, 'card103'), '賈詡冥陣 淨化': v(BASE, 'card103', 11)}
for out in ('card123', 'card211', 'card229'):
    for inn in ('card58', 'card159', 'card81', 'card114'):
        V[f'賈詡冥陣 {NM[inn]}換{NM[out]}'] = v(sw(out, inn), 'card103')
V = {k: x for k, x in V.items() if x}
json.dump({'floor': 82, 'seeds': list(range(96000, 96000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V), list(V))
