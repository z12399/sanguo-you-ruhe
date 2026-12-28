"""丙隊：甲隊拿掉陳武。看能不能取代乙隊當『對手帶頂級卡、沒有呂綺玲』時的進攻隊；新種子、全對手池。"""
from s9 import *
C10 = {'甲': (T1, 3), '乙': (T2, 5), '丙＝甲去掉陳武': ([YJ, MO, JY, DX, ZC, XS, ZJ], 3),
       '丙 甄姬→王越': ([YJ, MO, JY, DX, ZC, XS, WANGY], 3), '丙＋鮑三娘': ([YJ, MO, JY, DX, ZC, XS, ZJ, BS], 3), '丙＋曹衝': ([YJ, MO, JY, DX, ZC, XS, ZJ, '曹衝 藍瞳'], 3),
       '丙 甄姬→李儒': ([YJ, MO, JY, DX, ZC, XS, LR], 3)}
if __name__ == '__main__':
    H = verify_pool(); N = int(sys.argv[2]) if len(sys.argv) > 2 else 20; J, K = [], []
    use = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != 'all' else C10
    for nm in use:
        t, g = C10[nm]
        try: a = mine('／'.join(t), '復生', g)
        except ValueError as e: print('略過', nm, e); continue
        for k, u in H.items(): J.append((a, u, 'cross')); K.append((nm, '復生', g, *k))
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 925_000_000
    print(len(J) * N); R = run(J, N, seed, 's10', procs=6); pickle.dump((K, R), open(WORK / 's10.pkl', 'wb')); brief(K, R, N)
