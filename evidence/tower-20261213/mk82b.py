"""第 82 關第二輪：攻略 DGAN 實抓資料（曹操冥陣、左慈 Lv3、賈詡 Lv25、兵法鼓舞、敵淨化第 5 回合起）。
使用者版：曹操 5★70 推拿5 不動 → 冥陣改放可洗的賈詡；低等級左慈用 1★Lv1 血咒4（可洗）。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
rep = json.load(open('E:/sanguo-you-ruhe-local/private/tower82-r1.json', encoding='utf-8'))['state']['players']['down']['cards']
R = [dict(c['card'], skin=0) for c in rep]
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
def v(cards, sid=8, gate=4, wall=45000, lvl=76): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': wall, 'player_level': lvl, 'sid': sid, 'lvl': 60, 'gate': gate}
def mine(zuoci='card197', jiaxu='card103', ming='jiaxu', extra=None):
    L = ['card203', 'card217', jiaxu, 'card51', 'card64', zuoci, 'card211', 'card123']
    c = [dict(K[k]) for k in L]
    if ming == 'jiaxu': c[2]['inscription'] = 2203
    if extra: extra(c)
    return c
V = {'DGAN原陣 鼓舞 牆34000': v(R, 5, 0, 34000, 71), 'DGAN原陣 鼓舞': v(R, 5, 0), 'DGAN原陣 復生': v(R, 8), 'DGAN原陣 淨化': v(R, 11),
     '我的 賈詡冥陣 左慈Lv1 復生': v(mine()), '我的 賈詡冥陣 左慈Lv1 淨化': v(mine(), 11),
     '我的 賈詡冥陣 左慈3★70 復生': v(mine('card229')), '我的 賈詡冥陣 左慈1★70 復生': v(mine('card194')),
     '我的 賈詡Lv1冥陣 左慈Lv1 復生': v(mine(jiaxu='card182')), '我的 不洗 左慈Lv1 復生': v(mine(ming=None)),
     'DGAN原陣換我的左慈Lv1': v([K['card197'] if i == 5 else x for i, x in enumerate(R)], 5, 0)}
json.dump({'floor': 82, 'seeds': list(range(97000, 97000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
