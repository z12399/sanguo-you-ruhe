"""新種子複驗：甲、乙兩隊進攻；同套強隊改用不同兵法；再驗防守、血戰、競技場城牆。"""
from s5 import *
OPPSTR = [('鼓舞', 3), ('復生', 3), ('石膚', 3), ('雷暴', 4)]


def verify_pool():
    H = {}
    for n, i in MIRROR.items():
        for s, g in OPPSTR:
            for lab, st, lv, plv in (('同練度', 0, 70, 76), ('滿星90', 1, 90, 90)):
                H['同套 ' + n + ' ' + lab, s + str(g)] = mirror(i, st, lv, plv, s, g)
    for (t, k), u in pool().items(): H[t + '｜' + k, ''] = u
    for c in ('魔*孟獲', '魔*關羽', '黃舞蝶', '孫魯育', '徐芸', '禰衡', '張仲景', '紫虛', '張寧', '賀齊', '鄧艾', '左慈'):
        for b, (gid, sl) in BASE.items(): H['普通隊80＋' + c, b] = swap(gid, sl, c, 80, 80)
    return H


def brief(K, R, N):
    S, W = {}, {}
    for k, r in zip(K, R):
        S.setdefault(k[3], {}).setdefault(k[:3], []).append(r['win'] / N * 100)
        w = W.setdefault(k[3], [0, 0]); w[0] += r['wround']; w[1] += r['win']
    cs = list(dict.fromkeys(k[:3] for k in K)); print(cs)
    for o, v in S.items(): print(' '.join('%5.1f' % (sum(v[c]) / len(v[c])) for c in cs), '贏時回合 %.0f' % (W[o][0] / max(1, W[o][1])), o)


if __name__ == '__main__':
    H = verify_pool(); N = 40; J, K = [], []
    for nm, t, s, g in (('甲', T1, '復生', 3), ('甲', T1, '復生', 4), ('乙', T2, '復生', 3), ('乙', T2, '復生', 5)):
        a = mine('／'.join(t), s, g)
        for k, u in H.items(): J.append((a, u, 'cross')); K.append((nm, s, g, *k))
    print(len(J) * N); R = run(J, N, 918_000_000, 's6', procs=6); pickle.dump((K, R), open(WORK / 's6.pkl', 'wb')); brief(K, R, N)
