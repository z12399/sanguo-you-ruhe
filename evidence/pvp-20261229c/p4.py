"""血戰：對手不帶孫魯育時，現有隊與幾種拖延隊的攻防（電腦小批）。"""
from pcx import *
from teams import *
W = {
 '魔孟獲徐芸': '沙摩柯.冥陣 魔孟獲.青龍 徐芸.神速 關興.麒麟 張寧.神速 鞠義.衛道 臧霸.神速',
 '魔孟獲紫虛': '紫虛.神速 魔孟獲.青龍 沙摩柯.冥陣 張寧.神速 伏皇后.神速 董襲.神速 左慈.幻化',
}
O = {
 '乙隊': '@' + '／'.join([MO, YJ, JY, DX, ZC, WANGY, XS]),
 '甲隊': '@' + '／'.join([YJ, CW, MO, JY, DX, ZC, XS, ZJ]),
 '乙隊加荀彧': '@' + '／'.join([MO, YJ, JY, DX, ZC, WANGY, XY]),
}
if __name__ == '__main__':
    J = []
    for a, x in O.items():
        A = team(x, '復生', 3); B = team(x, '復生', 4)
        for b, y in W.items():
            U = team(y, '鼓舞', 3); J += [(a + ' 攻 ' + b, A, U, '血戰'), (a + ' 守 ' + b, U, B, '血戰')]
    pc(J, 3, workers=11)
