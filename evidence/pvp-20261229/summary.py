"""把各批 pkl 彙整成 results.json，並印定稿隊三批獨立種子的平均。"""
from acard import *
N = {'a1': 16, 'a2': 24, 'a3': 20, 'a4s': 16, 'a4i': 20, 'a5': 18, 'a6': 18, 'a7v': 50, 'a7l': 24, 'a7d': 30, 'a8m': 50, 'a8d': 60, 'a8r': 40, 'a9': 40}
NOTE = '數字＝我方勝率 %（a7d、a8d 是守住的 %）。n＝每格場數。對手鍵：練度（A 70 級、B 80、C 90）/隊型；a8r 為 對手兵法/隊型，值是 A、C 兩級。'
out = {'說明': NOTE}
P = {t: pickle.load(open(WORK / (t + '.pkl'), 'rb')) for t in N}
for t, S in P.items():
    out[t] = {'n': N[t], '結果': {' '.join(map(str, k)): {('/'.join(q) if isinstance(q, tuple) else q): (round(v, 1) if not isinstance(v, list) else [round(x, 1) for x in v]) for q, v in d.items()} for k, d in S.items()}}
json.dump(out, open(Path(__file__).with_name('results.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
for s, g in (('雷暴', 3), ('淨化', 5)):
    B = [(50, P['a7v']['于禁第2 王悅第5', s, g]), (50, P['a8m']['全升 70', s, g]), (40, P['a9']['定稿', s, g])]
    T = {q: sum(n * d[q] for n, d in B) / 140 for q in B[0][1]}
    print(s, g, '總 %.1f' % (sum(T.values()) / 24), ' '.join('%s %.0f' % (t, sum(v for q, v in T.items() if q[0] == t) / 8) for t in 'ABC'))
    for x in FOE: print('   ', x, ' '.join('%.0f' % T[t, x] for t in 'ABC'), '平均 %.0f' % (sum(T[t, x] for t in 'ABC') / 3))
B1 = {q: max(P['a9']['定稿', '雷暴', 3][q], P['a9']['定稿', '淨化', 5][q]) for q in P['a9']['定稿', '雷暴', 3]}
