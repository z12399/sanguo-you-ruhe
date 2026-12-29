"""血戰、男子防守：幾種「拖滿 40 回合」的現有卡隊，對大佬頂配（電腦小批）。"""
from pcx import *
from d1 import W
from p4 import W as W2
D = {
 '拖延左慈南華': '@左慈 幻化／南華 豪氣／徐庶 神速／于吉 豪氣／陸抗 悟法／王越 ／兀突骨 ',
 '拖延加沙摩柯': '@沙摩柯 冥陣／左慈 幻化／于吉 豪氣／徐庶 神速／南華 豪氣／荀彧 ／華佗 冥陣',
}
if __name__ == '__main__':
    J = []
    for a, x in D.items():
        A = team(x, '復生', 4); print(a, A['cost'])
        for b, y in {**W['血戰'], **W2}.items():
            for s, g in (('鼓舞', 3), ('復生', 4)): J.append((a + ' 守 ' + b + s, team(y, s, g), A, '血戰'))
    pc(J, 2, workers=11)
