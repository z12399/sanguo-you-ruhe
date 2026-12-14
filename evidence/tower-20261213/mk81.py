"""第 81 關（孫堅、蜀國 8 張）模擬規格：攻略回放原陣、使用者持有同名卡、逐張替換與假設銘文。
用法：python evidence/tower-20261213/mk81.py 輸出spec 場數"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
rep = json.load(open('E:/sanguo-you-ruhe-local/private/tower81-r1.json', encoding='utf-8'))['state']['players']['down']['cards']
R = [dict(c['card']) for c in rep]
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card']) for r in n}
# 回放順序：馬岱 魏延 黃忠 徐庶 鮑三娘 王桃 廖化 姜維 → 我的同名卡
MINE = ['card155', 'card68', 'card4', 'card152', 'card39', 'card32', 'card98', 'card140']
NAMES = ['馬岱', '魏延', '黃忠', '徐庶', '鮑三娘', '王桃', '廖化', '姜維']
M = [K[k] for k in MINE]
INS = {'城衛': 2209, '天罡': 2207, '神速': 2201, '重生5': 2164, '花魂': 1998, '還魂': 2208, '重生4': 2163}
def v(cards, wall=45000, lvl=76): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': wall, 'player_level': lvl, 'sid': 8, 'lvl': 60}
def ins(cards, i, name): c = [dict(x) for x in cards]; c[i]['inscription'] = INS[name]; return c
V = {'回放原陣牆36000': v(R, 36000, 72), '回放原陣': v(R), '我的原樣': v(M)}
for i, nm in enumerate(NAMES):
    c = [dict(x) for x in R]; c[i] = M[i]; V['回放換我的' + nm] = v(c)
V['我的＋馬岱城衛'] = v(ins(M, 0, '城衛'))
V['我的＋馬岱城衛＋兩花魂'] = v(ins(ins(ins(M, 0, '城衛'), 4, '花魂'), 5, '花魂'))
V['我的＋銘文全照回放'] = v([dict(m, inscription=r['inscription']) for m, r in zip(M, R)])
json.dump({'floor': 81, 'seeds': list(range(81000, 81000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V), 'variants')
