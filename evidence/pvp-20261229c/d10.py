"""選卡定稿隊的兩個補測：對手升到 90／100 級（當作符文、皮膚的替身）還剩多少；對八支中段隊的每場積分。"""
from cross import *
from d5 import MID
from d9 import P, TOP, O
N = 60
if __name__ == '__main__':
    J = []
    for a in O:
        A = legal(team(O[a], '復生', 4), '選卡')
        for lv in (80, 90, 100):
            for b in TOP:
                U = legal(team(P[b], '鼓舞', 3, 83, lv), '選卡'); J += [((a, '頂%d攻' % lv), A, U, '選卡'), ((a, '頂%d守' % lv), U, A, '選卡')]
        for s, g in (('復生', 4), ('鼓舞', 3)):
            for y in MID.values(): J.append(((a, '中段攻' + s), legal(team(O[a], s, g), '選卡'), legal(team(y, '鼓舞', 3, 83, 70), '選卡'), '選卡'))
        for y in MID.values(): J.append(((a, '中段守'), legal(team(y, '鼓舞', 3, 83, 70), '選卡'), A, '選卡'))
    if len(sys.argv) > 1: print(len(J) * N); sys.exit()
    R = fight(J, N, 1_209_500_000, 'd10')
    for k, v in R.items(): print('%-6s %s 進攻方勝%3.0f 積分%4.1f 回合%4.1f' % (*k, *v[:3]))
