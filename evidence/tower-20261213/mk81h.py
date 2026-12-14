"""第 81 關（使用者規則：已有五階以上銘文的卡不動）。新馬岱 5★60 洗城衛取代馬岱 5★70；陳到、司馬徽可洗任意銘文。
陳到／司馬徽配不同銘文，替換鮑三娘或黃忠。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
rep = json.load(open('E:/sanguo-you-ruhe-local/private/tower81-r1.json', encoding='utf-8'))['state']['players']['down']['cards']
MADAI60 = dict(rep[0]['card'], inscription=2209)  # 馬岱 5★60 evolve4 城衛（假設新馬岱已到 60 級）
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card']) for r in n}
REST = ['card68', 'card4', 'card152', 'card39', 'card32', 'card98', 'card140']  # 魏延 黃忠 徐庶 鮑三娘 王桃 廖化 姜維
INS = {'城主': 2206, '城衛': 2209, '重生5': 2164, '神速': 2201, '天罡': 2207, '豪氣': 2200, '冥陣': 2203}
def lin(sub=None):
    c = [MADAI60] + [dict(K[k]) for k in REST]
    for out, inst, ins in (sub or []):
        c[1 + REST.index(out)] = dict(K[inst], inscription=INS[ins])
    return {'lineup': ['card82'], 'down_cards': c, 'player_wall': 45000, 'player_level': 76, 'sid': 8, 'lvl': 60}
V = {'底：新馬岱60城衛': lin()}
for out, on in (('card39', '鮑三娘'), ('card4', '黃忠')):
    for ins in INS: V[f'陳到{ins}換{on}'] = lin([(out, 'card167', ins)])
    for ins in ('城主', '城衛', '重生5', '神速'): V[f'司馬徽{ins}換{on}'] = lin([(out, 'card175', ins)])
json.dump({'floor': 81, 'seeds': list(range(90000, 90000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(V))
if len(sys.argv) > 3 and sys.argv[3] == 'r2':  # 第二輪：前幾名與陳到＋司馬徽組合，新種子
    V = {'底：新馬岱60城衛': lin(), '陳到重生5換鮑三娘': lin([('card39', 'card167', '重生5')]),
         '陳到重生5換黃忠': lin([('card4', 'card167', '重生5')]), '陳到豪氣換黃忠': lin([('card4', 'card167', '豪氣')]),
         '陳到重生5換鮑三娘＋司馬徽神速換黃忠': lin([('card39', 'card167', '重生5'), ('card4', 'card175', '神速')]),
         '陳到重生5換鮑三娘＋司馬徽城主換黃忠': lin([('card39', 'card167', '重生5'), ('card4', 'card175', '城主')]),
         '陳到重生5換黃忠＋司馬徽城主換鮑三娘': lin([('card4', 'card167', '重生5'), ('card39', 'card175', '城主')])}
    json.dump({'floor': 81, 'seeds': list(range(91000, 91000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('r2', len(V))
if len(sys.argv) > 3 and sys.argv[3] == 'r3':  # 第三輪：司馬徽城主換黃忠固定，陳到銘文再比；第三張可洗卡（張飛 5★60 反擊4、關索 5★70 假死3）
    INS.update({'坚韧': 2212, '不屈': 2215, '花魂': 1998})
    base = [('card39', 'card167', '重生5'), ('card4', 'card175', '城主')]
    V = {'陳到重生5＋司馬徽城主': lin(base)}
    for ins in ('城主', '豪氣', '天罡', '城衛', '坚韧', '不屈'): V[f'陳到{ins}＋司馬徽城主'] = lin([('card39', 'card167', ins), base[1]])
    V['司馬徽重生5＋陳到城主'] = lin([('card39', 'card175', '重生5'), ('card4', 'card167', '城主')])
    json.dump({'floor': 81, 'seeds': list(range(92000, 92000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('r3', len(V))
if len(sys.argv) > 3 and sys.argv[3] == 'gate':  # 復生從第幾回合起可用（strategystartturn）：0、3、4、5、6
    best = lin([('card39', 'card167', '重生5'), ('card4', 'card175', '城主')])
    V = {f'復生第{g}回合起': dict(best, gate=g) for g in (0, 3, 4, 5, 6)}
    json.dump({'floor': 81, 'seeds': list(range(93000, 93000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('gate', len(V))
if len(sys.argv) > 3 and sys.argv[3] == 'shensu':  # 陳到神速（同種子對照 gate 組的「復生第0回合起」）
    V = {'陳到神速＋司馬徽城主': lin([('card39', 'card167', '神速'), ('card4', 'card175', '城主')])}
    json.dump({'floor': 81, 'seeds': list(range(93000, 93000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('shensu', len(V))
if len(sys.argv) > 3 and sys.argv[3] == 'liao':  # 廖化冥陣 vs 還魂；陳到維持現有五階（離間5／毒咒5）是否還要洗。復生第4回合起。
    INS.update({'離間5': 2024, '毒咒5': 2014})
    def L(cd, liao='card98'):
        v = lin([('card39', 'card167', cd), ('card4', 'card175', '城主')])
        if liao != 'card98': v['down_cards'][1 + REST.index('card98')] = dict(K[liao])
        return dict(v, gate=4)
    V = {'陳到重生5 廖化還魂': L('重生5'), '陳到重生5 廖化冥陣': L('重生5', 'card142'),
         '陳到離間5（不洗）': L('離間5'), '陳到毒咒5（不洗）': L('毒咒5'), '陳到神速': L('神速'), '陳到豪氣': L('豪氣')}
    json.dump({'floor': 81, 'seeds': list(range(95000, 95000 + ns)), 'player_wall': 45000, 'enemy_gate': 3, 'variants': V}, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('liao', len(V))
