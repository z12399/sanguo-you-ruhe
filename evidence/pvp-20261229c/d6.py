"""選卡：以「賈詡換朵思」為底的組合，加上零成本版、省命運!版、80 級版。對手＝五強＋頂配版的同一隊（賈詡召喚）。"""
from cross import *
from d2 import P
from d3 import TOP as T5
P = {**P, '賈詡召喚': '張郃.神速 嚴顏.神速 郭嘉.命運 祝融.神速 魯肅.神速 張讓.命運 賈詡.神速 諸葛瑾.花魂'}
TOP = T5 + ('賈詡召喚',)
ZH, YA, GJ, ZR, LS, ZR2, JX, ZGJ = '張郃 神速', '嚴顏 神速 ~70', '郭嘉 花魂 +命運 ~70', '祝融 淨化5 ~70', '魯肅 蜀緣', '張讓 +命運 ~70', '賈詡 神速 ~70', '諸葛瑾 花魂 ~70'
JW, DS = '姜維 神速 ~70', '朵思大王 ~70'
j = lambda *c: '@' + '／'.join(c)
O = {
 '賈詡底': j(ZH, YA, GJ, ZR, LS, ZR2, JX, ZGJ), '姜維首': j(JW, YA, GJ, ZR, LS, ZR2, JX, ZGJ), '嚴顏首姜維': j(YA, JW, GJ, ZR, LS, ZR2, JX, ZGJ),
 '嚴顏首張郃': j(YA, ZH, GJ, ZR, LS, ZR2, JX, ZGJ), '賈詡首朵思': j(JX, YA, GJ, ZR, LS, ZR2, DS, ZGJ), '賈詡第三': j(ZH, YA, JX, ZR, LS, ZR2, GJ, ZGJ),
 '姜維補尾': j(ZH, YA, GJ, ZR, LS, ZR2, JX, JW),
 '一顆命運': j(ZH, YA, GJ, ZR, LS, '張讓 花魂 ~70', JX, ZGJ), '命運給諸葛瑾': j(ZH, YA, GJ, ZR, LS, '張讓 花魂 ~70', JX, '諸葛瑾 花魂 +命運 ~70'),
 '不用命運': j(ZH, YA, '郭嘉 花魂 ~70', ZR, LS, '張讓 花魂 ~70', JX, ZGJ),
 '零成本': j(ZH, '嚴顏 神速', '郭嘉 花魂', '祝融 淨化5', LS, '張讓 花魂', '賈詡 神速', '諸葛瑾 花魂'),
 '全80': j('張郃 神速 ~80', '嚴顏 神速 ~80', '郭嘉 花魂 +命運 ~80', '祝融 淨化5 ~80', '魯肅 蜀緣 ~80', '張讓 +命運 ~80', '賈詡 神速 ~80', '諸葛瑾 花魂 ~80'),
}
SS = (('復生', 4), ('鼓舞', 3)); N = 60
if __name__ == '__main__':
    J = []
    for a, x in O.items():
        for s, g in SS:
            A = legal(team(x, s, g), '選卡')
            for b in TOP:
                U = legal(team(P[b], '鼓舞', 3), '選卡'); J += [(('攻', a, s, b), A, U, '選卡'), (('守', a, s, b), U, A, '選卡')]
    if len(sys.argv) > 1: print(len(J) * N); sys.exit()
    R = fight(J, N, 1_205_000_000, 'd6'); av = lambda q, i: sum(v[i] for v in q) / len(q)
    for a in O:
        for s, _ in SS:
            at = [R['攻', a, s, b] for b in TOP]; de = [R['守', a, s, b] for b in TOP]
            print('%-7s %s 進攻勝%3.0f 積分%4.1f 守住%3.0f ｜攻%s 守%s' % (a, s, av(at, 0), av(at, 1), 100 - av(de, 0), [round(v[0]) for v in at], [round(100 - v[0]) for v in de]))
