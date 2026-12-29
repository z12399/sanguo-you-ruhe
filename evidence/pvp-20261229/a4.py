"""第四輪：(s) 11 種兵法 × 起始回合；(i) 各卡依功能挑的銘文。底＝曹真 曹沖 于禁 鍾會 張讓 陳武 鮑三娘 王悅。"""
from a1 import *
W1 = [CZ, CC, YJ, ZH, ZR, CW, BS, WYUE]
W2 = [CZ, CC, YJ, ZH, ZR, CW, BS, LZ]
W3 = [CZ, CC, YJ, ZH, ZR, LZ, XD, BS]
OPT = {
    0: ['豪氣', '虎符', '命運', '神速', '刃甲5', '天罡', '推拿5', '花魂', '城主'],
    1: None,
    2: ['悟法', '多重5', '豪氣', '天罡', '神速', '城主', '還魂', '紅瞳', '藍瞳'],
    3: ['神速', '虎符', '還魂', '豪氣', '緩速', '悟法', '重生5', '多重5'],
    4: ['命運', '虎符', '還魂', '神速', '緩速', '豪氣', '魏緣', '血咒5'],
    5: ['城主', '虎符', '還魂', '緩速', '豪氣', '劍心'],
    6: ['悟法', '多重5', '豪氣', '神速', '還魂', '虎符', '天罡'],
    7: ['神速', '天罡', '緩速', '還魂', '劍心', '刃甲5', '麒麟', '重生5'],
}
def swap1(b, i, ins):
    x = list(b); x[i] = x[i] + ' +' + ins; return x
def variants(b):
    D = {'底': b}
    for i, L in OPT.items():
        for ins in L or ():
            D['%s %s' % (b[i].split()[0], ins)] = swap1(b, i, ins)
    for v in ('推拿5', '鬥魂', '天罡', '紅瞳', '雷咒5'):
        x = list(b); x[1] = '曹衝 ' + v; D['曹沖 ' + v] = x
    out = {}
    for k, t in D.items():
        try: mine('／'.join(t), '雷暴', 3); out[k] = '／'.join(t)
        except ValueError as e: print('略過', k, e)
    return out
if __name__ == '__main__':
    if sys.argv[1] == 's':
        go({'王悅': '／'.join(W1), '盧植': '／'.join(W2)}, [(s, g) for s in list(G.SID)[1:] for g in (3, 5)] , 16, 933_000_000, 'a4s', show=50)
    else:
        go(variants(W1), [('雷暴', 3)], 20, 934_000_000, 'a4i', show=70)
