"""把對真實陣容的各批 pkl 彙整成 results-real.json（勝率 %；defend 批是守住的 %）。"""
from acard import *
N = {'r1': 40, 'r2': 30, 'r3': 30, 'r5a': 60, 'r5d': 40, 'r6': 40, 'r7': 40, 'r8': 30, 'r10': 30, 'r11': 30, 'r12a': 100, 'r12b': 100, 'r12s': 60, 'r12n': 100, 'r12p': 60, 'r12y': 80, 'r12z': 150, 'r12x': 80, 'r12d': 60, 'r13': 100, 'r13d': 60, 'final_a': 150, 'final_d': 100, 'final_g': 120, 'final5_a': 150, 'final5_d': 100, 'now_d': 100, 'now_a': 100}
out = {'說明': '鍵＝隊名 兵法 起始回合；值＝{對手當時名次: 我方勝率 %}。r5d、r12p、r12x、r12d、r13d、final_d、final5_d、now_d 是我方防守守住的 %。final_g＝對手兵法第 4、5、6 回合起合計。n＝每格場數。final5＝王元姬 50 級，報告用這批；final＝60 級。隊伍內容見 anti.py 與 README。'}
for t, n in N.items():
    S = pickle.load(open(WORK / (t + '.pkl'), 'rb')); out[t] = {'n': n, '結果': {' '.join(map(str, k)): {str(q): round(v, 1) for q, v in d.items()} for k, d in S.items()}}
json.dump(out, open(Path(__file__).with_name('results-real.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
