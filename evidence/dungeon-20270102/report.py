"""把探地牢助手的紀錄（page.json）整理成表：python report.py <page.json> <輸出.csv>。印出場數、輸的關、每段的模擬預期與實際、裝過的銘文、拿到的卡。
CSV 一關一列：關、敵陣、敵陣編號、模擬勝率、結果、兵法、出戰的隊、這關前選了什麼、五個候選。"""
import csv, json, sys
from pathlib import Path

OLD = Path(__file__).resolve().parent.parent / 'dungeon-20261225'; src, out = (str(Path(x).resolve()) for x in sys.argv[1:3]); sys.path.insert(0, str(OLD))
import os; os.chdir(OLD)
import rogsim as R, auto as A

d = json.load(open(src, encoding='utf-8')); L = d['log']; pre = {}; rows = []; name = lambda c, i: '%s[%s]' % (c, i) if i else c
for x in L:
    if x['kind'] == 'ins': pre[x['stage']] = ('%s→%s%s' % (x['ins'], x['to'], '（蓋掉%s）' % x['old'] if x.get('old') else '') if x['ins'] else '不選', x['opts'])
    elif x['kind'] == 'card': pre[x['stage']] = ('拿 ' + '、'.join(x['cards']), x['opts'])
    elif x['kind'] == 'open': pre[1] = ('開局 ' + '、'.join(x['cards']), x['opts'])
    elif x['kind'] == 'fight': w, o = pre.get(x['stage'], ('', [])); rows.append([x['stage'], R.ROG[x['lid']].get('name'), x['lid'], round(100 * x['p'], 1), '勝' if x['win'] else '敗', A.SNAME[x['sid']], '、'.join(name(*t) for t in x['team']), w, '、'.join(o)])
with open(out, 'w', encoding='utf-8', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(['關', '敵陣', '敵陣編號', '模擬勝率', '結果', '兵法', '出戰（照上場順序）', '這關前選的', '候選']); w.writerows(rows)
F = [x for x in L if x['kind'] == 'fight']; print('打了 %d 場、輸 %d 場：' % (len(F), sum(not x['win'] for x in F)), '、'.join('第 %d 關 %s（模擬 %.0f%%）' % (x['stage'], R.ROG[x['lid']].get('name'), 100 * x['p']) for x in F if not x['win']) or '沒有'); print('重置／刷新用掉：', d['used'], '剩', d['left'])
for a in range(1, 401, 50):
    G = [x for x in F if a <= x['stage'] < a + 50]
    if G: print('第 %d～%d 關：%d 場，模擬平均 %.1f%%、預期輸 %.2f 場、實際輸 %d 場；最低 %s' % (a, a + 49, len(G), 100 * sum(x['p'] for x in G) / len(G), sum(1 - x['p'] for x in G), sum(not x['win'] for x in G), '、'.join('第 %d 關 %.0f%%' % (x['stage'], 100 * x['p']) for x in sorted(G, key=lambda x: x['p'])[:3])))
print('拿到的卡：', '；'.join('第%d關前 %s' % (x['stage'], '、'.join(x['cards'])) for x in L if x['kind'] == 'card' and x['stage'] > 200)); print('裝的銘文（第 201 關後）：', '；'.join('第%d關前 %s→%s' % (x['stage'], x['ins'], x['to']) for x in L if x['kind'] == 'ins' and x['ins'] and x['stage'] > 200)); print('最後持牌 %d 張：' % len(d['owned']), '、'.join(name(*t) for t in d['owned']))
