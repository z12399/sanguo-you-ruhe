"""選卡：使用者現有卡的隊伍，對十種路線裡最強的五隊（滿星 80 級），攻守各測，兵法一起比。"""
from cross import *
from d2 import P
from p3 import O as A3
from p5 import O as A5
TOP = ('孟優吞復活', '召喚命運', '魏國連擊', '控場減攻', '蜀國成長')
O = {**A3, **A5}
if __name__ == '__main__':
    J = []
    for a, x in O.items():
        for s, g in (('復生', 4), ('鼓舞', 3), ('術鏡', 3)):
            A = legal(team(x, s, g), '選卡')
            for b in TOP:
                U = team(P[b], '鼓舞', 3)
                J += [(('攻', a, s, b), A, U, '選卡'), (('守', a, s, b), U, A, '選卡')]
    R = fight(J, 80, 1_202_000_000, 'd3')
    av = lambda q, i: sum(v[i] for v in q) / len(q)
    rows = []
    for a in O:
        for s in ('復生', '鼓舞', '術鏡'):
            at = [R['攻', a, s, b] for b in TOP]; de = [R['守', a, s, b] for b in TOP]
            rows.append((av(at, 0), a, s, av(at, 1), 100 - av(de, 0), [round(v[0]) for v in at], [round(100 - v[0]) for v in de]))
    print('對手順序', TOP)
    for r in sorted(rows, reverse=True): print('%-8s %s 進攻勝%3.0f 積分%4.1f 守住%3.0f ｜攻%s 守%s' % (r[1], r[2], r[0], r[3], r[4], r[5], r[6]))
