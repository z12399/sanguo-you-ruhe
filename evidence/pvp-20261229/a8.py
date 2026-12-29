"""定稿：站位固定為 曹真 于禁 曹沖 鍾會 王悅 張讓 陳武 鮑三娘。m＝最省升級；d＝防守；r＝對手換兵法。"""
from a7 import *
FO = 'cz yj cc zh w zr cw bs'
FIN = order(L(zr=ZR), FO)
MIN = {
    '全升 70': FIN,
    '曹真 70、鍾會 1、張讓 50': order(L(zr='張讓 花魂', zh='鍾會'), FO),
    '曹真 60、鍾會 1、張讓 50': order(L(zr='張讓 花魂', zh='鍾會', cz='曹真 ~60 +推拿5'), FO),
    '曹真 60、鍾會 60、張讓 50': order(L(zr='張讓 花魂', zh='鍾會 ~60', cz='曹真 ~60 +推拿5'), FO),
    '曹真 70、鍾會 1、張讓 50、于禁 80': order(L(zr='張讓 花魂', zh='鍾會', yj='于禁 體魄5 ~80'), FO),
    '曹真 80、鍾會 1、張讓 50': order(L(zr='張讓 花魂', zh='鍾會', cz='曹真 ~80 +推拿5'), FO),
    '陳武換城主那張': order(L(zr=ZR, cw='陳武 城主'), FO),
}
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'm':
        go({k: '／'.join(v) for k, v in MIN.items()}, [('雷暴', 3), ('淨化', 5)], 50, 940_000_000, 'a8m', show=30)
    if w == 'd':
        n = 60; J, K = [], []; m4 = '／'.join(MIN['曹真 70、鍾會 1、張讓 50'])
        for nm, t in (('定稿', '／'.join(FIN)), ('最省', m4), ('于禁第3', '／'.join(FREE['于禁第3']))):
            for s, g in (('雷暴', 3), ('淨化', 5), ('淨化', 4)):
                a = side(t, s, g)
                for k, u in foes().items(): J.append((u, a, 'arena')); K.append((nm, s, g, k))
        R = run(J, n, 941_000_000, 'a8d', procs=6); S = {}
        for k, r in zip(K, R): S.setdefault(k[:3], {})[k[3]] = 100 - r['win'] / n * 100
        pickle.dump(S, open(WORK / 'a8d.pkl', 'wb'))
        for k, d in sorted(S.items(), key=lambda x: -sum(x[1].values())):
            print('%.0f' % (sum(d.values()) / len(d)), ' '.join('%.0f' % (sum(v for q, v in d.items() if q[0] == t) / 8) for t in 'ABC'), ' '.join('%s%.0f' % (x, sum(v for q, v in d.items() if q[1] == x) / 3) for x in FOE), k)
    if w == 'r':
        n = 40; J, K = [], []
        for s, g in (('雷暴', 3), ('淨化', 5)):
            a = side('／'.join(FIN), s, g)
            for es, eg in (('鼓舞', 3), ('復生', 3), ('雷暴', 3), ('淨化', 3)):
                for t in 'AC':
                    for x, v in FOE.items():
                        J.append((a, squad(v[0], *TIERS[t], es, eg), 'arena')); K.append((s + str(g), es, x))
        R = run(J, n, 942_000_000, 'a8r', procs=6); S = {}
        for k, r in zip(K, R): S.setdefault(k[:2], {}).setdefault(k[2], []).append(r['win'] / n * 100)
        pickle.dump(S, open(WORK / 'a8r.pkl', 'wb'))
        for k, d in S.items(): print('%.0f' % (sum(sum(v) / 2 for v in d.values()) / 8), k, ' '.join('%s%.0f' % (x, sum(v) / 2) for x, v in d.items()))
