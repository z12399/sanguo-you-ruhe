"""選卡：拿分效率。大佬版（滿星 80）和我方隊各去打「中段玩家」（同路線、70 級、五階銘文），比每場積分。"""
from cross import *
from d2 import P
from d4 import O as V
SUB = {'明王': '推拿5', '幻化': '還魂', '七殺': '神速', '悟法': '神速', '青龍': '推拿5', '麒麟': '豪氣', '命運': '花魂', '貪狼': '神速', '天罡': '天罡'}
def mid(x):
    o = []
    for w in x.split():
        n, i = w.split('.'); i = SUB.get(i, i); c = ID[ALIAS.get(n, n)]
        bad = G.CONFLICT.get((c, int(G.CARD[c].get('maxstar'))), ())
        for k in (i, '推拿5', '還魂', '豪氣', '淨化5'):
            if G.INS_BY_NAME[k] not in bad: break
        o.append(n + '.' + k)
    return ' '.join(o)
MID = {k: mid(P[k]) for k in ('孟優吞復活', '召喚命運', '魏國連擊', '控場減攻', '蜀國成長', '群雄吸血', '孫策扣牆', '徐盛王元姬')}
if __name__ == '__main__':
    US = {'我 ' + k: V[k] for k in ('底', '賈詡換朵思')}; US['我 魏'] = __import__('p3').O['魏']; BIG = {'大佬 ' + k: P[k] for k in ('孟優吞復活', '召喚命運', '魏國連擊')}
    J = []
    for a, x in {**US, **BIG}.items():
        for s, g in (('鼓舞', 3), ('復生', 4), ('爆破', 3)):
            A = legal(team(x, s, g), '選卡')
            for b, y in MID.items():
                U = legal(team(y, '鼓舞', 3, 83, 70), '選卡'); J += [((a, s), A, U, '選卡')]
                if s == '復生': J += [((a, '守'), U, A, '選卡')]
    if len(sys.argv) > 1: print(len(J), MID); sys.exit()
    R = fight(J, 100, 1_204_000_000, 'd5')
    for k, v in R.items(): print('%-10s %s 進攻方勝%3.0f 積分%4.1f 回合%4.1f' % (*k, *v[:3]))
