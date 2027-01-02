"""由 cards.json 與 items.json 產生 docs/owned-now.md（給人和子對話看的持有清單）。用法：python evidence/roster-20270102/render.py [輸出檔]"""
import json, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; D = json.loads((H / 'cards.json').read_text('utf8')); X = json.loads((H / 'items.json').read_text('utf8'))
CAMP = json.loads((H / 'camps.json').read_text('utf8')); NAME = {'0': '魏', '1': '蜀', '2': '吳', '3': '群', '5': '素材'}
g = lambda c: c['card']; camp = lambda c: CAMP.get(str(g(c)['id']), '5')
order = lambda c: (-g(c)['level'], -g(c)['stars'], c['tw'])
C = D['cards']; ready = [c for c in C if g(c)['level'] >= 50 and camp(c) != '5']
side = [c for c in C if c not in ready and camp(c) != '5' and (g(c)['stars'] >= 4 or g(c)['evolve'] >= 3 or c['tw'] in ('于吉', '左慈', '宋朝', '許褚', '司馬徽') and (g(c)['stars'] >= 3 or c['ins_tw'] != '無'))]
rest = [c for c in C if c not in ready and c not in side]
n = lambda v: f'{v:,}'; L = []; w = L.append
w('# 目前持有：卡、兵法、銘文、道具\n')
w(f"更新：{X['captured']}。從模擬器裡的遊戲唯讀讀出。這次對過畫面的：元寶、銅錢、水晶、丹藥、禮券、玩家等級和 VIP；同一套讀法 12/23 全部對過，一致。\n")
w('**查等級、星級、銘文先看這頁，不用重抓。** 使用者說卡組有變才更新，做法在最後一節。模擬要用的完整數值在 [cards.json](../evidence/roster-20270102/cards.json)，道具與兵法在 [items.json](../evidence/roster-20270102/items.json)。\n')
p = X['player']; w(f"玩家 {p['level']} 級、VIP{p['vip']}，統率上限 {p['cost_limit']}，出戰 {p['deck_slots']} 格。共 {len(C)} 張卡。同名卡同隊只能上一張。\n")
w('## 兵法\n'); w('| 兵法 | 等級 | 升到 60 級還要 |\n|---|---:|---:|')
top = [s for s in X['strategies'] if s['level'] == 60]; w(f"| {'、'.join(s['name'] for s in top)}（{len(top)} 種） | 60 | 已滿 |")
for s in X['strategies']:
    if s['level'] < 60: w(f"| {s['name']} | {s['level']} | {n(s['to_60'])} {s['currency']} |")
w('\n重傷、鎮魂沒有。未滿級的五種在一般模式只能照實際等級用；探地牢裡所有兵法固定 60 級。\n')
c = X['strategy_cost_by_level']; acc = lambda k: sum(c[str(i)] for i in range(2, k + 1))
w('五種未滿級的兵法共用同一張費用表（遊戲記憶體裡的現用表，升級按鈕上的數字也對過）：\n'); w('| 從 1 級升到 | ' + ' | '.join(str(k) for k in range(10, 61, 10)) + ' |\n|---|' + '---:|' * 6)
w('| 累計 | ' + ' | '.join(n(acc(k)) for k in range(10, 61, 10)) + ' |'); w('| 最後一級 | ' + ' | '.join(n(c[str(k)]) for k in range(10, 61, 10)) + ' |')
w(f"\n1→2 級 1,200。20 級前每級多 200，之後每級多 400，40 級後多 600，50 級後多 1,000，最後兩級各多 2,000。舊紀錄寫暈眩約 413,000 元寶，是用「每級多 200」推到底算錯的，正確是 {n(acc(60))}。\n")
w('## 可以用的卡（50 級以上）\n'); w('進化 5 以上才能裝六階銘文。統率含銘文。\n')
for k in '0123':
    R = sorted([q for q in ready if camp(q) == k], key=order); w(f'### {NAME[k]}（{len(R)} 張）\n\n| 卡 | 星 | 等級 | 進化 | 銘文 | 統率 |\n|---|---:|---:|---:|---|---:|')
    for q in R: w(f"| {q['tw']} | {g(q)['stars']} | {g(q)['level']} | {g(q)['evolve']} | {q['ins_tw']} | {q['cost']} |")
    w('')
w('## 還沒練的卡\n'); w('50 級以下，四星以上、進化過，或有用途的。\n')
for k in '0123':
    R = sorted([q for q in side if camp(q) == k], key=order)
    w(f"- **{NAME[k]}**：" + '、'.join(f"{q['tw']} {g(q)['stars']}★{g(q)['level']}" + (f"（{q['ins_tw']}）" if q['ins_tw'] != '無' else '') for q in R))
w(f'\n其餘 {len(rest)} 張是低星或材料卡：' + '、'.join(f'{a}×{b}' if b > 1 else a for a, b in sorted(Counter(f"{q['tw']} {g(q)['stars']}★" for q in rest).items(), key=lambda t: (-t[1], t[0]))) + '。\n')
w('## 備用銘文（在背包，沒裝在卡上）\n')
for t, lab in ((7, '七階'), (6, '六階'), (5, '五階'), (4, '四階'), (3, '三階'), (1, '一階')):
    I = [i for i in X['inscriptions'] if i['tier'] == t]
    if I: w(f"- **{lab} {sum(i['count'] for i in I)} 顆**：" + '、'.join(i['name'] + (f"×{i['count']}" if i['count'] > 1 else '') for i in I))
six = [q for q in sorted(C, key=order) if q['ins_tw'].endswith(('!', '#', '*'))]
w('\n已裝在卡上的六階：' + '、'.join(f"{q['tw']} {q['ins_tw']}" for q in six) + '。符文沒有。\n')
w('## 道具\n\n| 道具 | 數量 | 用途 | 核對 |\n|---|---:|---|---|')
for i in X['items']: w(f"| {i['name']} | {n(i['count'])} | {i['use']} | {i['checked']} |")
w('\n## 卡魂\n'); w('S 卡 30 個合成一張一星。12/23 抽看 14 種，和畫面一致。\n')
for k in '0123':
    R = sorted([s for s in X['souls'] if s['camp'] == k], key=lambda s: -s['count']); w(f"- **{NAME[k]}**：" + '、'.join(f"{s['name']} {s['count']}" for s in R))
w('\n' + (H / 'tail.md').read_text('utf8').strip())
out = Path(sys.argv[1]) if len(sys.argv) > 1 else H.parents[1] / 'docs/owned-now.md'; out.write_text('\n'.join(L) + '\n', 'utf8', newline='\n')
print(len(ready), len(side), len(rest), len(L))
