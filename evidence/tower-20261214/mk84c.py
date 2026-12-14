"""第 84 關：花魂（1998）假設。使用者最佳陣，把花魂放在可洗的王異／辛憲英／蔡文姬（及假設其他卡）。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
U = dict(董白='card193', 文鴛='card143', 王桃='card32', 甄姬='card211', 尚香='card192', 鮑三娘='card39', 小喬='card94', 辛憲英='card231',
         王異='card95', 蔡文姬='card74', 諸葛果='card258', 花曼='card149', 王悅='card115')
HH = 1998
def L(*xs):
    out = []
    for x in xs:
        nm, hh = (x[:-1], True) if x.endswith('*') else (x, False)
        c = dict(K[U[nm]])
        if hh: c['inscription'] = HH
        out.append(c)
    return out
def v(cards): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': 45000, 'player_level': 76, 'sid': 11, 'lvl': 60, 'gate': 0}
V = {
 '0 最佳（無花魂）': v(L('文鴛', '董白', '王桃', '甄姬', '尚香', '鮑三娘', '小喬', '辛憲英')),
 '1 辛憲英花魂': v(L('文鴛', '董白', '王桃', '甄姬', '尚香', '鮑三娘', '小喬', '辛憲英*')),
 '2 王異花魂換小喬＋辛花魂': v(L('文鴛', '董白', '王桃', '甄姬', '尚香', '鮑三娘', '王異*', '辛憲英*')),
 '3 三張花魂（王異 蔡文姬 辛）': v(L('文鴛', '董白', '王桃', '尚香', '鮑三娘', '王異*', '蔡文姬*', '辛憲英*')),
 '4 花魂前置（文鴛 王異* 董白 蔡* …）': v(L('文鴛', '王異*', '董白', '蔡文姬*', '王桃', '尚香', '鮑三娘', '辛憲英*')),
 '5 假設董白花魂（不可洗，對照）': v(L('文鴛', '董白*', '王桃', '甄姬', '尚香', '鮑三娘', '小喬', '辛憲英')),
 '6 假設王桃花魂（早死墊位）': v(L('文鴛', '王桃*', '董白', '甄姬', '尚香', '鮑三娘', '小喬', '辛憲英*')),
}
json.dump({'floor': 84, 'seeds': list(range(150000, 150000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
