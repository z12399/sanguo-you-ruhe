"""第 84 關缺口對照：攻略1 拿掉卑彌呼／伏皇后換使用者的卡；使用者最佳陣假設加入卑彌呼／伏皇后（攻略1 那張）。"""
import json, sys
sys.path.insert(0, 'evidence/tower-20261214')
spec_out, ns = sys.argv[1], int(sys.argv[2])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
s = json.load(open('E:/sanguo-you-ruhe-local/private/tower84-r1.json', encoding='utf-8'))['state']; d = s['players']['down']
R1 = [dict(c['card'], skin=0) for c in d['cards']]  # 文鴛 卑彌呼 伏皇后 甄姬 辛憲英 諸葛果 曹嬰 董白
BEI, FU = R1[1], R1[2]
U = dict(董白='card193', 文鴛='card143', 王桃神速='card32', 甄姬='card211', 尚香明王='card192', 鮑三娘='card39', 小喬神速='card94', 辛憲英='card231', 諸葛果='card258')
best = ['文鴛', '董白', '王桃神速', '甄姬', '尚香明王', '鮑三娘', '小喬神速', '辛憲英']
def v(cards, wall=45000, sid=11, lvl=60): return {'lineup': ['card82'], 'down_cards': cards, 'player_wall': wall, 'player_level': 76, 'sid': sid, 'lvl': lvl, 'gate': 0}
mine = lambda L: [dict(K[U[x]]) for x in L]
V = {
 '攻略1 原版（牆45000）': v(R1, sid=12, lvl=1),
 '攻略1 卑彌呼→我的董白（原董白位→我的王桃）': v([R1[0], dict(K[U['董白']]), R1[2], R1[3], R1[4], R1[5], R1[6], dict(K[U['王桃神速']])], sid=12, lvl=1),
 '攻略1 伏皇后→我的王桃神速': v([R1[0], R1[1], dict(K[U['王桃神速']]), R1[3], R1[4], R1[5], R1[6], R1[7]], sid=12, lvl=1),
 '我的最佳': v(mine(best)),
 '我的最佳 王桃→假設卑彌呼': v(mine(best[:2]) + [BEI] + mine(best[3:])),
 '我的最佳 小喬→假設伏皇后': v(mine(best[:6]) + [FU] + mine(best[7:])),
 '我的最佳 兩張都換': v(mine(best[:2]) + [BEI] + mine(best[3:6]) + [FU] + mine(best[7:])),
 '我的最佳 牆20萬（看瓶頸）': v(mine(best), wall=200000),
}
json.dump({'floor': 84, 'seeds': list(range(140000, 140000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
