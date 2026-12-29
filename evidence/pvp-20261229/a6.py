"""第六輪：曹真推拿5＋曹沖鬥魂 的組合與站位。"""
from a5 import *
ZRM = '張讓 ~70 花魂 +命運'
def L(cz=CZT, cc=CCD, yj=YJ, zh=ZH, zr=ZRM, cw=CW, bs=BS, w=WYUE): return dict(cz=cz, cc=cc, yj=yj, zh=zh, zr=zr, cw=cw, bs=bs, w=w)
def order(d, o='cz cc yj zh zr cw bs w'): return [d[k] for k in o.split()]
D = {
    '免費版（張讓花魂）': order(L(zr=ZR)),
    '命運版': order(L()),
    '命運 鍾會重生5': order(L(zh=ZH + ' +重生5')),
    '命運 鍾會豪氣': order(L(zh=ZH + ' +豪氣')),
    '命運 于禁豪氣': order(L(yj=YJ + ' +豪氣')),
    '命運 陳武→趙忠': order(L(cw=ZZ)),
    '命運 張讓最後': order(L(), 'cz cc yj zh cw bs w zr'),
    '命運 張讓第3': order(L(), 'cz cc zr yj zh cw bs w'),
    '命運 鮑三娘第4': order(L(), 'cz cc yj bs zh zr cw w'),
    '命運 王悅第5': order(L(), 'cz cc yj zh w zr cw bs'),
    '命運 于禁第2': order(L(), 'cz yj cc zh zr cw bs w'),
    '命運 陳武最後': order(L(), 'cz cc yj zh zr bs w cw'),
    '命運 鮑三娘張讓前移': order(L(), 'cz cc yj zr bs zh cw w'),
}
D = {k: '／'.join(v) for k, v in D.items()}
if __name__ == '__main__':
    go(D, [('雷暴', 3), ('淨化', 5), ('雷暴', 5)], 18, 936_000_000, 'a6', show=60)
