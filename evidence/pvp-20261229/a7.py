"""定稿複驗（新種子）：v＝免費版站位與兵法；l＝升級與替代；d＝當防守隊。"""
from a6 import *
FREE = {
    '于禁第3': order(L(zr=ZR)),
    '于禁第2': order(L(zr=ZR), 'cz yj cc zh zr cw bs w'),
    '王悅第5': order(L(zr=ZR), 'cz cc yj zh w zr cw bs'),
    '于禁第2 王悅第5': order(L(zr=ZR), 'cz yj cc zh w zr cw bs'),
    '命運 于禁第2': order(L(), 'cz yj cc zh zr cw bs w'),
}
O2 = 'cz yj cc zh zr cw bs w'
RAW = lambda t: t.replace(' ~70', '')
LV = {
    '基準': order(L(zr=ZR), O2),
    '曹真不升（29）': order(L(zr=ZR, cz='曹真 +推拿5'), O2),
    '鍾會不升（1）': order(L(zr=ZR, zh='鍾會'), O2),
    '張讓不升（50）': order(L(zr='張讓 花魂'), O2),
    '三張都不升': order(L(zr='張讓 花魂', zh='鍾會', cz='曹真 +推拿5'), O2),
    '三張只到 60': order(L(zr='張讓 花魂 ~60', zh='鍾會 ~60', cz='曹真 ~60 +推拿5'), O2),
    '曹真 80': order(L(zr=ZR, cz='曹真 ~80 +推拿5'), O2),
    '于禁 80': order(L(zr=ZR, yj='于禁 體魄5 ~80'), O2),
    '張讓 80': order(L(zr='張讓 花魂 ~80'), O2),
    '王悅 80': order(L(zr=ZR, w='王悅 豪氣 ~80'), O2),
    '曹真不換推拿': order(L(zr=ZR, cz=CZ), O2),
    '曹沖用藍瞳': order(L(zr=ZR, cc=CC), O2),
    '第一版': T['第一版'].split('／'),
}
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'v':
        go({k: '／'.join(v) for k, v in FREE.items()}, [('雷暴', 3), ('雷暴', 5), ('淨化', 5)], 50, 937_000_000, 'a7v', show=60)
    if w == 'l':
        go({k: '／'.join(v) for k, v in LV.items()}, [('雷暴', 3), ('淨化', 5)], 24, 938_000_000, 'a7l', show=60)
    if w == 'd':
        n = 30; J, K = [], []
        for nm in ('于禁第3', '于禁第2'):
            for s, g in (('雷暴', 3), ('雷暴', 5), ('淨化', 5), ('復生', 4), ('骨刺', 5)):
                a = side('／'.join(FREE[nm]), s, g)
                for k, u in foes().items(): J.append((u, a, 'arena')); K.append((nm, s, g, k))
        R = run(J, n, 939_000_000, 'a7d', procs=6); S = {}
        for k, r in zip(K, R): S.setdefault(k[:3], {})[k[3]] = 100 - r['win'] / n * 100
        pickle.dump(S, open(WORK / 'a7d.pkl', 'wb'))
        for k, d in sorted(S.items(), key=lambda x: -sum(x[1].values())):
            print('%.0f' % (sum(d.values()) / len(d)), ' '.join('%.0f' % (sum(v for q, v in d.items() if q[0] == t) / 8) for t in 'ABC'), ' '.join('%s%.0f' % (x, sum(v for q, v in d.items() if q[1] == x) / 3) for x in FOE), k)
