"""爬坡找隊：0% 的敵陣在規劃關數搜不出方向，先在較低關數找到打得贏的隊，再一段一段提高關數、拿上一段的好隊當起點繼續改。
關數從第 201 關起（我方固定 Lv90），只有敵方變強。用法：python climb.py <敵陣,敵陣> <每段秒數> [最多幾張還沒拿到的卡，預設 0] [新卡名單，逗號分隔]"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, draft, fast, cross


def idle():
    if R.CORES == 'little': import deepown; deepown.idle()


STEPS = (201, 225, 250, 275, 300, 320, 335, 355, 380)


def climb(own, l, secs, new=(), maxnew=0, tag='cl', say=print, steps=STEPS, extra=()):
    """extra＝額外起點 [(卡名順序, 兵法)]。回傳 [(關數, 勝率, 隊, 兵法)]。"""
    al = own + [(c, '') for c in new]; pos = {n: i for i, (n, _) in enumerate(al)}; X = cross.cross(own, steps[0], l, tag=tag + 'x', keep=30); seeds = [(tuple(pos[n] for n in t), s, 0) for t, s in list(extra) + [(t, s) for _, t, s in X]]; out = []; i = 0
    say('%s%d 第%d關 互試 %.0f%% 兵法%d' % (R.ROG[l].get('name'), l, steps[0], 100 * X[0][0], X[0][2]), flush=True); low = 0
    while i < len(steps):
        T = steps[i]

        def one(k):
            o = fast.Few(al, T, [l], tag='%s%d' % (tag, k)); o.m0, o.maxnew = len(own), maxnew; o.rng.seed(time.time_ns() + k); ban = seeds[0][1] if k == 2 else None
            if ban: fast.other(o, ban)
            s = [c for c in seeds if c[1] != ban] if ban else seeds if k == 0 else seeds[::2]
            r = o.search(seeds=[c for c in s if o.ok(c[0])], wide=100, secs=secs, final=300); return o, r
        with ThreadPoolExecutor(3) as ex: V = list(ex.map(one, range(3)))
        o = V[0][0]; al_r = sorted(((p, c) for _, r in V for p, c in r), key=lambda x: -x[0]); seen = []
        for _, c in al_r:
            if c not in seen: seen.append(c)
        seeds = seen[:24] + [c for q, _ in V for c in q.top(6)]; seeds = list(dict.fromkeys(seeds)); p, c = al_r[0]; out.append((T, p, [list(al[q]) for q in c[0]], c[1]))
        say('  第%d關 %.0f%%（%s）%s' % (T, 100 * p, '/'.join('%.0f' % (100 * r[0][0]) for _, r in V), o.text(c)), flush=True)
        if T >= 300: draft.save({l: [[[list(al[q]) for q in c[0]], c[1], round(p, 3)] for p, c in al_r[:6]]}, {l: T})
        if p < .12:
            low += 1
            if low >= 2: break                                  # 同一關再給一次機會，還是不行就停
        else: i += 1; low = 0
        idle()
    return out


if __name__ == '__main__':
    own = [tuple(x) for x in B.load()['owned']]; have = {n for n, _ in own}; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 0; new = [c for c in (sys.argv[4].split(',') if len(sys.argv) > 4 else draft.pool(have) if mx else []) if c not in have]
    for l in map(int, sys.argv[1].split(',')): climb(own, l, float(sys.argv[2]), new, mx)
