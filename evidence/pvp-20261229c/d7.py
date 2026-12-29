"""賈詡召喚隊的打法搬到血戰、男子（這兩種可用全部勢力）行不行；加上使用者的沙摩柯冥陣、左慈幻化!。"""
from cross import *
from d1 import W
from p4 import W as W2
from d6 import j, ZH, YA, ZR, LS, JX, JW
ZGJ, GJ, ZR2 = '諸葛瑾 花魂 ~70', '郭嘉 花魂 ~70', '張讓 花魂 ~70'
O = {
 '賈詡召喚': (j(ZH, YA, GJ, ZR, LS, ZR2, JX, ZGJ), ('血戰',)),
 '賈詡召喚男': (j(ZH, YA, GJ, JW, LS, ZR2, JX, ZGJ), ('血戰', '男子')),
 '賈詡沙摩柯': (j('沙摩柯 冥陣', YA, GJ, JX, LS, ZR2, '左慈 幻化', ZGJ), ('血戰', '男子')),
 '賈詡左慈于吉': (j('左慈 幻化', YA, GJ, JX, LS, ZR2, '于吉 豪氣', ZGJ), ('血戰', '男子')),
}
if __name__ == '__main__':
    J = []
    for a, (x, ms) in O.items():
        for s, g in (('復生', 4), ('鼓舞', 3)):
            for m in ms:
                A = legal(team(x, s, g), m)
                for b, y in ({**W['血戰'], **W2} if m == '血戰' else W['男子']).items():
                    U = team(y, '鼓舞', 3); J += [((m, a, s, b, '攻'), A, U, m), ((m, a, s, b, '守'), U, A, m)]
    if len(sys.argv) > 1: print(len(J) * 40); sys.exit()
    R = fight(J, 40, 1_206_000_000, 'd7')
    for k, v in R.items():
        if k[4] == '攻': print('%s %s %s 對 %s：進攻勝%3.0f 積分%4.1f 守住%3.0f' % (*k[:4], v[0], v[1], 100 - R[(*k[:4], '守')][0]))
