"""把 outputs/pvp/c*.pkl 彙整成 results.json（勝率 %；c4d、c5d、c6d、c6x 是我方防守守住的 %）。"""
from peak import *
N = {'c1': 60, 'c2': 120, 'c3': 120, 'c4l': 140, 'c4d': 120, 'c4s': 100, 'c4g': 160, 'c5a': 120, 'c5e': 200, 'c5v': 400, 'c5d': 120, 'c6a': 300, 'c6d': 240, 'c6x': 240, 'c6s': 120, 'c65': 200}
out = {'說明': '鍵＝隊名 兵法 起始回合；值＝{對手名次: %}。n＝每格場數（對手兵法起始回合合計；c4s 第 4 名以後只有一半）。隊伍內容見同名腳本。'}
for t, n in N.items():
    S = pickle.load(open(WORK / (t + '.pkl'), 'rb')); out[t] = {'n': n, '結果': {' '.join(map(str, k)): {str(q): round(v, 1) for q, v in d.items()} for k, d in S.items()}}
json.dump(out, open(Path(__file__).with_name('results.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
