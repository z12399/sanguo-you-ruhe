"""選卡：進攻快攻隊（魏國連擊的現有卡版）怎麼排，看對六支頂配和八支中段隊的勝率與每場積分。"""
from cross import *
from d5 import MID
from d6 import P, TOP, j
ZH, CC, LJ, ZL, WY, JX, GJ = '張郃 神速', '曹操 推拿5', '樂進 推拿5 ~70', '張遼 神速 ~70', '文鴦 七殺', '賈詡 神速 ~70', '郭嘉 花魂 ~70'
O = {
 '現況': '@張郃 神速／曹操 推拿5／樂進 推拿5／張遼 神速／文鴦 七殺／賈詡 神速／郭嘉 花魂／青州兵 貪婪',
 '全70': j(ZH, CC, LJ, ZL, WY, JX, GJ, '青州兵 貪婪'),
 '徐晃換郭嘉': j(ZH, CC, LJ, ZL, WY, JX, '徐晃 淨化5'),
 '司馬懿換郭嘉': j(ZH, CC, LJ, '司馬懿 貪婪 ~70', ZL, WY, JX),
 '賈詡第三': j(ZH, CC, JX, LJ, ZL, WY, GJ, '青州兵 貪婪'),
 '嚴顏換張遼': j(ZH, CC, LJ, '嚴顏 神速 ~70', WY, JX, GJ),
}
if __name__ == '__main__':
    J = []
    for a, x in O.items():
        for s, g in (('鼓舞', 3), ('復生', 4)):
            A = legal(team(x, s, g), '選卡')
            for z, D in (('頂', {b: P[b] for b in TOP}), ('中', MID)):
                for b, y in D.items():
                    U = legal(team(y, '鼓舞', 3, 83, 80 if z == '頂' else 70), '選卡'); J.append(((a, s, z, b), A, U, '選卡'))
    if len(sys.argv) > 1: print(len(J) * 60); sys.exit()
    R = fight(J, 60, 1_207_000_000, 'd8'); av = lambda q, i: sum(v[i] for v in q) / len(q)
    for a in O:
        for s in ('鼓舞', '復生'):
            t = [R[a, s, '頂', b] for b in TOP]; m = [R[a, s, '中', b] for b in MID]
            print('%-7s %s 對頂配 勝%3.0f 積分%4.1f %s ｜對中段 勝%3.0f 積分%4.1f %s' % (a, s, av(t, 0), av(t, 1), [round(v[0]) for v in t], av(m, 0), av(m, 1), [round(v[0]) for v in m]))
