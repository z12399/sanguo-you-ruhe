"""選卡定稿複驗（新種子）：嚴顏領頭的賈詡召喚隊四個花費階段，三種起始回合；對手七支頂配，各用鼓舞第 3 回合與復生第 4 回合。"""
from cross import *
from d6 import P, TOP as T6, j
P = {**P, '賈詡召喚嚴首': '嚴顏.神速 張郃.神速 郭嘉.命運 祝融.神速 魯肅.神速 張讓.命運 賈詡.神速 諸葛瑾.花魂'}
TOP = T6 + ('賈詡召喚嚴首',)
def T(l, f): return j('嚴顏 神速' + l, '張郃 神速' + (l if l == ' ~80' else ''), '郭嘉 花魂' + (' +命運' if f else '') + l, '祝融 淨化5' + l, '魯肅 蜀緣' + (l if l == ' ~80' else ''), '張讓 ' + ('+命運' if f else '花魂') + l, '賈詡 神速' + l, '諸葛瑾 花魂' + l)
O = {'零成本': T('', 0), '升70': T(' ~70', 0), '升70兩命運': T(' ~70', 1), '全80兩命運': T(' ~80', 1)}
SS = (('復生', 3), ('復生', 4), ('復生', 5)); US = (('鼓舞', 3), ('復生', 4)); N = 60
if __name__ == '__main__':
    J = []
    for a, x in O.items():
        for s, g in SS:
            A = legal(team(x, s, g), '選卡')
            for b in TOP:
                for us in US:
                    U = legal(team(P[b], *us), '選卡'); J += [(('攻', a, g, b), A, U, '選卡'), (('守', a, g, b), U, A, '選卡')]
    if len(sys.argv) > 1: print(len(J) * N, legal(team(O['升70'], '復生', 4), '選卡')['cost']); sys.exit()
    R = fight(J, N, 1_208_500_000, 'd9'); av = lambda q, i: sum(v[i] for v in q) / len(q); print('對手', TOP)
    for a in O:
        for _, g in SS:
            at = [R['攻', a, g, b] for b in TOP]; de = [R['守', a, g, b] for b in TOP]
            print('%-6s 復生第%d 進攻勝%3.0f 積分%4.1f 回合%4.1f 守住%3.0f ｜攻%s 守%s' % (a, g, av(at, 0), av(at, 1), av(at, 2), 100 - av(de, 0), [round(v[0]) for v in at], [round(100 - v[0]) for v in de]))
