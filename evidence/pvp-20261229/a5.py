"""第五輪：曹真推拿5 之後的組合；對手加入同隊鏡像。"""
from a1 import *
CZT, CCD, CCT = CZ + ' +推拿5', '曹衝 鬥魂', '曹衝 天罡'
P = [CZT, CC, YJ, ZH, ZR, CW, BS, WYUE]
def sub(**k):
    x = list(P)
    for i, v in k.items(): x[int(i[1])] = v
    return x
D = {
    '推5': P,
    '推5 曹沖鬥魂': sub(p1=CCD),
    '推5 鍾會豪氣': sub(p3=ZH + ' +豪氣'),
    '推5 鍾會重生5': sub(p3=ZH + ' +重生5'),
    '推5 鍾會虎符': sub(p3=ZH + ' +虎符'),
    '推5 張讓命運': sub(p4='張讓 ~70 花魂 +命運'),
    '推5 于禁豪氣': sub(p2=YJ + ' +豪氣'),
    '推5 張讓命運 鍾會重生5': sub(p4='張讓 ~70 花魂 +命運', p3=ZH + ' +重生5'),
    '推5 陳武→盧植': sub(p5=LZ),
    '推5 王悅→盧植': sub(p7=LZ),
    '推5 陳武→漢獻帝': sub(p5=XD),
    '推5 鍾會→盧植（留兩張魏）': sub(p3=LZ),
    '推5 鍾會→王元姬': sub(p3=WYJ),
    '推5 陳武→趙忠': sub(p5=ZZ),
}
D = {k: '／'.join(v) for k, v in D.items()}
if __name__ == '__main__':
    go(D, [('雷暴', 3), ('淨化', 5), ('雷暴', 5)], 18, 935_000_000, 'a5', show=60)
