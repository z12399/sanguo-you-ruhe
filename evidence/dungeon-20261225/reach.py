"""大概能推到第幾關：現在的牌 vs 全局計畫湊齊以後，各敵陣在幾個關數的最好勝率，再用 decide.py 同樣的由後往前算（打不打、刷不刷都照期望值）得到期望終點。
計畫的缺件是一路慢慢收集的，所以第三個估計假設再過 FILL 關才湊齊，中間線性靠近。用法：python reach.py [每點場數] [湊齊需要幾關]"""
import collections, json, math, sys, time
import rogsim as R, brain as B, libd, decide

TS = (230, 255, 280, 300, 318, 335, 352, 370, 395, 420)
lg = lambda p: math.log(p / (1 - p)); clip = lambda p: min(.995, max(.004, p))


def table(P, a, n, tag):
    """P＝plan.json，a＝每張卡的銘文。每組敵陣先在第 270、336 關各粗打一輪，各留前 3 隊，再到每個關數細打。"""
    E = {}; enc = lambda x: E.setdefault(x, R.deck([x])[0]); own = set(a); C = {int(l): [(tuple(t), s) for t, s in v if all(c in own for c in t)] for l, v in P['sh'].items()}

    def deck(t, T):
        d = tuple(enc((c, a[c])) for c in t)
        while R.cost(d) > R.cap(T): d = d[:-1]
        return d
    J = [(l, t, s, T) for l in C for t, s in C[l] for T in (270, 336) if T > 300 or l < 329]; z = R.run([(deck(t, T), s, 0, T, l) for l, t, s, T in J], 24, seed0=301, tag=tag); by = collections.defaultdict(list)
    for (l, t, s, T), o in zip(J, z): by[(l, T)].append((o['win'], t, s))
    K = {l: list(dict.fromkeys(x[1:] for T in (270, 336) for x in sorted(by[(l, T)], key=lambda x: -x[0])[:3])) for l in C}; J = [(l, t, s, T) for l in K for t, s in K[l] for T in TS if T >= 300 or l < 329]
    z = R.run([(deck(t, T), s, 0, T, l) for l, t, s, T in J], n, seed0=302, tag=tag); out = collections.defaultdict(dict)
    for (l, t, s, T), o in zip(J, z): out[l][T] = max(out[l].get(T, 0), o['win'] / o['n'])
    return out


def at(v, s):
    T = sorted(v); y = [lg(clip(v[t])) for t in T]
    if s <= T[0]: return y[0] + .03 * (T[0] - s)
    i = len(T) - 2 if s >= T[-1] else max(k for k in range(len(T) - 1) if T[k] <= s); k = (y[i + 1] - y[i]) / (T[i + 1] - T[i])
    return y[-1] + min(-.01, k) * (s - T[-1]) if s > T[-1] else y[i] + k * (s - T[i])


def end(f, start, left):
    """f(敵陣, 關數)＝logit 勝率。回傳期望終點（最後打贏的關數）。"""
    def dist(stage, gain=0):
        ids = [l for l in R.level_ids(stage)]; vs = R.virtual(stage); return tuple((1 / len(ids), round(1 / (1 + math.exp(-(f(l, vs, stage) if l >= 300 else 4.6))), 2)) for l in ids)
    decide.dist = dist; V = decide.build(start, 0., 480); return start - 1 + V[start][left['重置']][left['刷新']]


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60; fill = int(sys.argv[2]) if len(sys.argv) > 2 else 90; t0 = time.time(); P = json.load(open(R.WORK / 'plan.json', encoding='utf-8')); d = B.load(); own = dict(tuple(x) for x in d['owned']); st = libd.stage_now(d); left = d['left']
    A = table(P, own, n, 'rc'); pl = {**own, **{c: i for c, i in P['a'].items()}}
    for t, x in {(tuple(t), s): 1 for v in P['sh'].values() for t, s in v}:
        for c in t: pl.setdefault(c, '')
    Z = table(P, pl, n, 'rc'); avg = lambda M, T: sum(M[l][T] for l in M if l in R.level_ids(T) and T in M[l]) / sum(l in R.level_ids(T) and T in M[l] for l in M)
    for T in TS: print('第%d關 平均勝率：現在 %.0f%% → 計畫湊齊 %.0f%%' % (T, 100 * avg(A, T), 100 * avg(Z, T)))
    f0 = lambda l, v, s: at(A[l], v); f1 = lambda l, v, s: at(Z[l], v); w = lambda s: min(1, max(0, (s - st) / fill)); f2 = lambda l, v, s: f0(l, v, s) + w(s) * max(0, f1(l, v, s) - f0(l, v, s))
    print('從第 %d 關起、剩 %d 次重置 %d 次刷新，期望終點：只靠現在的牌 第 %.0f 關；計畫馬上湊齊 第 %.0f 關；%d 關後才湊齊 第 %.0f 關（%.0f 秒）' % (st, left['重置'], left['刷新'], end(f0, st, left), end(f1, st, left), fill, end(f2, st, left), time.time() - t0))
    json.dump(dict(t=time.time(), now={l: v for l, v in A.items()}, plan={l: v for l, v in Z.items()}), open(R.WORK / 'reach.json', 'w'))
