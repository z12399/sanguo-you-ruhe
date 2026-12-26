"""爬坡找隊：0% 的敵陣在規劃關數搜不出方向，先在較低關數找到打得贏的隊，再一段一段提高關數、拿上一段的好隊當起點繼續改。
2026-12-26：伏皇后隊（330）直接搜第 335 關是 0%，爬坡找到 95%。三個搜尋各走各的（島）：不限制／不准用目前好隊都有的某張關鍵卡／不准用目前最好的兵法，免得全部卡在同一種打法。
用法：python climb.py <敵陣,敵陣> <每段秒數> [最多幾張還沒拿到的卡，預設 0] [新卡名單，逗號分隔]"""
import collections, os, random, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, draft, fast, cross


def idle():
    if R.CORES == 'little' or os.environ.get('SG_BG'): import deepown; deepown.idle()      # 背景搜尋每一段之間讓路；推關程式自己呼叫時不等


STEPS = (80, 105, 120, 135, 150, 163, 175, 186, 201, 218, 235, 250, 265, 280, 295, 307, 318, 330)          # 第 201 關起我方固定 Lv90，只有敵方變強


def begin(own, l, tag):
    """從第 265 關往下，找第一個「現有好隊互試有 55% 以上」的關數當起點。"""
    for i in (12, 10, 8, 6, 4, 2, 0) if l >= 300 else (7, 5, 3, 1, 0):
        X = cross.cross(own, STEPS[i], l, tag=tag + 'x', keep=30)
        if X[0][0] >= .55: break
    return [s for s in STEPS[i:] if l >= 300 or s < 201], X      # 200 系列只到第 200 關


def climb(own, l, secs, new=(), maxnew=0, tag='cl', say=print, steps=None, extra=()):
    """extra＝額外起點 [(卡名順序, 兵法)]。steps 不給就自動決定起點關數。回傳 [(關數, 勝率, 隊, 兵法)]。"""
    al = own + [(c, '') for c in new]; pos = {n: i for i, (n, _) in enumerate(al)}; steps, X = (steps, cross.cross(own, steps[0], l, tag=tag + 'x', keep=30)) if steps else begin(own, l, tag)
    seeds = [(tuple(pos[n] for n in t), s, 0) for t, s in list(extra) + [(t, s) for _, t, s in X]]; out = []; i = low = 0
    ban = X[0][2]; cnt = collections.Counter(pos[n] for _, t, _ in X[:8] for n in t); key = random.choice([c for c, k in cnt.items() if k >= 7] or [cnt.most_common(1)[0][0]])      # 好隊幾乎都有的卡，抽一張不准用
    say('%s%d 第%d關 互試 %.0f%% 兵法%d；第二島不准用%s，第三島不准用兵法%d' % (R.ROG[l].get('name'), l, steps[0], 100 * X[0][0], X[0][2], al[key][0], ban), flush=True); pops = [seeds] * 3
    while i < len(steps):
        T = steps[i]

        def one(k):
            o = fast.Few(al, T, [l], tag='%s%d' % (tag, k), mix=(.3, .5, .4)[k]); o.m0, o.maxnew = len(own), maxnew; o.rng.seed(time.time_ns() + k)
            if k == 1: o.out = frozenset([key])
            if k == 2: fast.other(o, ban)
            r = o.search(seeds=[c for c in pops[k] if o.ok(c[0]) and c[1] in o.sids], wide=100, secs=secs, final=300); return o, r
        with ThreadPoolExecutor(3) as ex: V = list(ex.map(one, range(3)))
        mine = [list(dict.fromkeys([c for _, c in r] + o.top(20))) for o, r in V]; pops = [list(dict.fromkeys(mine[k] + [c for q in range(3) if q != k for c in mine[q][:8]])) for k in range(3)]      # 各島留自己的，別島的好隊也帶幾隊（不合限制的會自動剔除）
        o = V[0][0]; al_r = sorted(((p, c) for _, r in V for p, c in r), key=lambda x: -x[0]); p, c = al_r[0]; out.append((T, p, [list(al[q]) for q in c[0]], c[1]))
        say('  第%d關 %.0f%%（%s）%s' % (T, 100 * p, '/'.join('%.0f' % (100 * r[0][0]) for _, r in V), o.text(c)), flush=True)
        if T >= 186: draft.save({l: [[[list(al[q]) for q in c[0]], c[1], round(p, 3)] for p, c in al_r[:8]]}, {l: T})
        if p < .12:
            low += 1
            if low >= 2: break                                  # 同一關再給一次機會，還是不行就停
        else: i += 1; low = 0
        idle()
    return out


if __name__ == '__main__':
    own = [tuple(x) for x in B.load()['owned']]; have = {n for n, _ in own}; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 0; new = [c for c in (sys.argv[4].split(',') if len(sys.argv) > 4 else draft.pool(have) if mx else []) if c not in have]
    for l in map(int, sys.argv[1].split(',')): climb(own, l, float(sys.argv[2]), new, mx)
