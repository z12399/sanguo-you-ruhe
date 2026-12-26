"""有隨機格的敵陣：輸過一次後，如果知道對方「？」實際是哪張，重打的勝率能多多少。
假設：重置後敵方的隨機卡不變（待實測）。每組拿隊庫裡最好的 K 隊，對每個版本各打 2n 場；前半選隊、後半評分（避免挑到運氣好的）。
印出：首戰平均勝率、輸了之後同一隊再打、輸了之後看清版本再換隊。用法：python versgain.py <敵陣,敵陣…> [K] [n]"""
import sys
import numpy as np
import rogsim as R, brain as B, draft


def ids(a): return [l for x in a.split(',') for l in (range(int(x.split('-')[0]), int(x.split('-')[1]) + 1) if '-' in x else [int(x)]) if l in R.ROG]


def matrix(l, own, K=30, n=60, tag='vg', T=None):
    T = T or draft.TL(l); ins = dict(own); V = R.enemy_versions(l); k = len(V); J = []
    for r in draft.own_rows(own, l, 3 * K):
        d = R.deck([(c, ins[c]) for c in r[0]])
        if R.cost(d) <= R.cap(T): J.append((d, r[1], 0, T, l))
    J = list(dict.fromkeys(J))[:K]; m = 2 * n; b = R.run(J, m * k, seed0=9100, tag=tag)
    z = np.array([[int(c) for c in x['bits']] for x in b], dtype=np.float32).reshape(len(J), k, m)
    return J, z[:, :, :n].mean(2), z[:, :, n:].mean(2)


if __name__ == '__main__':
    own = [tuple(x) for x in B.load()['owned']]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 30; n = int(sys.argv[3]) if len(sys.argv) > 3 else 60; S = []
    for l in ids(sys.argv[1]):
        if len(R.enemy_versions(l)) < 2: continue
        J, a, b = matrix(l, own, K, n); s = a.mean(1).argmax(); p = b[s]; w = 1 - p; z = w.sum()
        if z < .02 * len(p): continue
        w = w / z; again = float((w * p).sum()); know = float((w * b[a.argmax(0), range(a.shape[1])]).sum()); g = [(w[:, None] * a.T).sum(0).argmax()][0]; mid = float((w * b[g]).sum())
        S.append((l, p.mean(), again, mid, know)); print('%s%d 首戰 %.0f%%｜輸了再打：同隊 %.0f%%、照機率換隊 %.0f%%、看清再換 %.0f%%｜各版本' % (R.ROG[l].get('name'), l, 100 * p.mean(), 100 * again, 100 * mid, 100 * know), ' '.join('%.0f/%.0f' % (100 * x, 100 * y) for x, y in zip(p, b[a.argmax(0), range(a.shape[1])])), flush=True)
    if S: print('平均：首戰 %.0f%%、同隊 %.0f%%、照機率換 %.0f%%、看清再換 %.0f%%' % tuple(100 * np.mean([s[i] for s in S]) for i in range(1, 5)))
