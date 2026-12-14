"""第 84 關（花*關索，上陣女性卡 8 張）：使用者女性卡陣容（機制設計）＋攻略基準。sid 依使用者持有 Lv60 兵法。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}; KC = {r['instance']: r['cost'] for r in n}
C = dict(董白='card193', 諸葛果='card258', 文鴛='card143', 鮑三娘='card39', 甄姬='card211', 尚香明王='card192', 尚香橫掃='card179',
         尚香爆破='card47', 辛憲英='card231', 王異='card95', 小喬神速='card94', 花曼='card149', 王悅='card115', 王桃神速='card32',
         貂蟬神速='card208', 貂蟬悟法='card60', 祝融='card73', 大喬='card57', 蔡文姬='card74')
S = dict(援兵=2, 鼓舞=5, 復生=8, 淨化=11, 毀滅=9)
def v(names, sid='援兵', gate=0):
    L = [C[x] for x in names]; cost = sum(KC[k] for k in L)
    assert len(set(names)) == 8 and cost <= 166, (names, cost)
    return {'lineup': ['card82'], 'down_cards': [dict(K[k]) for k in L], 'player_wall': 45000, 'player_level': 76, 'sid': S[sid], 'lvl': 60, 'gate': gate}, cost
base = ['董白', '文鴛', '諸葛果', '尚香明王', '甄姬', '鮑三娘', '辛憲英', '王異']
plans = {
 'A 董白文鴛諸葛果尚香甄姬鮑辛王異': base,
 'B A換王異→小喬神速': base[:7] + ['小喬神速'],
 'C A換辛憲英→花曼': base[:6] + ['花曼', '王異'],
 'D A換辛→王悅': base[:6] + ['王悅', '王異'],
 'E 文鴛先手': ['文鴛', '董白', '諸葛果', '尚香明王', '甄姬', '鮑三娘', '辛憲英', '王異'],
 'F 鮑三娘提前': ['董白', '鮑三娘', '文鴛', '諸葛果', '尚香明王', '甄姬', '辛憲英', '王異'],
 'G 尚香橫掃': ['董白', '文鴛', '諸葛果', '尚香橫掃', '甄姬', '鮑三娘', '辛憲英', '王異'],
 'H 尚香爆破': ['董白', '文鴛', '諸葛果', '尚香爆破', '甄姬', '鮑三娘', '辛憲英', '王異'],
 'I 吸血向：董白諸葛果尚香王悅花曼甄姬鮑文鴛': ['董白', '諸葛果', '尚香明王', '王悅', '花曼', '甄姬', '鮑三娘', '文鴛'],
 'J 無董白（王桃神速）': ['王桃神速', '文鴛', '諸葛果', '尚香明王', '甄姬', '鮑三娘', '辛憲英', '王異'],
 'K 貂蟬神速換甄姬': ['董白', '文鴛', '諸葛果', '尚香明王', '貂蟬神速', '鮑三娘', '辛憲英', '王異'],
}
V = {}
for nm, L in plans.items():
    x, cost = v(L); V[nm + f'（{cost}）'] = x
for sid in ('鼓舞', '復生', '淨化', '毀滅'):
    x, cost = v(base, sid); V[f'A 兵法{sid}'] = x
for i in (1, 2, 3, 4):  # 攻略基準（城牆照實戰）
    s = json.load(open(f'E:/sanguo-you-ruhe-local/private/tower84-r{i}.json', encoding='utf-8'))['state']; d = s['players']['down']
    V[f'攻略{i}'] = {'lineup': ['card82'], 'down_cards': [dict(c['card'], skin=0) for c in d['cards']], 'player_wall': d['initial_wall_hp'],
                    'player_level': 76, 'sid': d['strategy']['id'], 'lvl': d['strategy']['level'], 'gate': 4 if i == 4 else d['strategy_round_gate']}
json.dump({'floor': 84, 'seeds': list(range(120000, 120000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V},
          open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
