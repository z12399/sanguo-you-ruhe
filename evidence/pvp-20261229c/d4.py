"""選卡：以「召喚2命運」為底，一次換一個位置，看每個位置的貢獻；再看升 80 級值多少。對手同 d3（五強）。"""
from cross import *
from d2 import P
from d3 import TOP
B = ['張郃 神速', '嚴顏 神速', '郭嘉 花魂 +命運 ~70', '祝融 淨化5 ~70', '魯肅 蜀緣', '張讓 +命運 ~70', '朵思大王 ~70', '諸葛瑾 花魂 ~70']
def sw(**k):
    b = list(B)
    for p, v in k.items(): b[int(p[1:]) - 1] = v
    return '@' + '／'.join(x for x in b if x)
O = {
 '底': sw(), '孟優換朵思': sw(p7='孟優 淨化5'), '姜維換張郃': sw(p1='姜維 神速 ~70'), '司馬懿換朵思': sw(p7='司馬懿 貪婪 ~70'),
 '曹操換諸葛瑾': sw(p8='曹操 推拿5', p7='') , '王元姬換諸葛瑾': sw(p8='王元姬 +花魂 ~70'), '賈詡換朵思': sw(p7='賈詡 神速 ~70'),
 '龐統換諸葛瑾': sw(p8='龐統 還魂 ~70', p7=''), '嚴顏第一': sw(p1='嚴顏 神速', p2='張郃 神速'), '孫尚香換張郃': sw(p1='孫尚香 明王'),
 '嚴顏祝融80': sw(p2='嚴顏 神速 ~80', p4='祝融 淨化5 ~80'), '命運兩張80': sw(p3='郭嘉 花魂 +命運 ~80', p6='張讓 +命運 ~80'),
 '四張80': sw(p2='嚴顏 神速 ~80', p4='祝融 淨化5 ~80', p3='郭嘉 花魂 +命運 ~80', p6='張讓 +命運 ~80'), '無命運': sw(p3='郭嘉 花魂 ~70', p6='張讓 花魂 ~70'),
}
if __name__ == '__main__':
    J = []
    for a, x in list(O.items()):
        try: ts = {(s, g): legal(team(x, s, g), '選卡') for s, g in (('復生', 4), ('鼓舞', 3))}
        except AssertionError as e: print(a, '不合規', e); del O[a]; continue
        for (s, g), A in ts.items():
            for b in TOP:
                U = team(P[b], '鼓舞', 3); J += [(('攻', a, s, b), A, U, '選卡'), (('守', a, s, b), U, A, '選卡')]
    if len(sys.argv) > 1: print(len(J)); sys.exit()
    R = fight(J, 80, 1_203_000_000, 'd4'); av = lambda q, i: sum(v[i] for v in q) / len(q)
    for a in O:
        for s in ('復生', '鼓舞'):
            at = [R['攻', a, s, b] for b in TOP]; de = [R['守', a, s, b] for b in TOP]
            print('%-8s %s 進攻勝%3.0f 積分%4.1f 守住%3.0f ｜攻%s 守%s' % (a, s, av(at, 0), av(at, 1), 100 - av(de, 0), [round(v[0]) for v in at], [round(100 - v[0]) for v in de]))
