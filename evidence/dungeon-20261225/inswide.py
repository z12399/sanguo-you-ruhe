"""挑銘文（廣）：五個選項 × 每張能裝的卡，對後面關段的每組敵陣，
把裝了新銘文的那張卡「原位更新」或「換進現有好陣容的任一位置」，看各敵陣最佳勝率的平均升多少。
比 brain.choose_ins_lib 多看了目前沒上場的卡。用法：python inswide.py <關數> "<五個銘文>" [評估關數]"""
import collections, json, sys, time
import rogsim as R, libd, brain as B


def horizon(stage): return max(66, stage + 14) if stage < 60 else stage + 14


def choose(owned, options, stage, T=None, tag='iw', teams=3, per=6, quiet=True):
    have = dict(owned); T = T or horizon(stage); cap = R.cap(T); ids = R.level_ids(T); t0 = time.time(); fights = 0
    enc = {n: R.deck([(n, i)])[0] for n, i in owned}; cost = {n: R.cost([enc[n]]) for n in enc}

    def run(items, k, seed0):
        """items＝[(deck, sid, lid)] → [(勝率, 剩餘卡差)]"""
        nonlocal fights; u = list(dict.fromkeys(items)); fights += len(u) * k
        res = R.run([(d, s, 0, T, l) for d, s, l in u], k, seed0=seed0, tag=tag) if u else []
        m = {x: (o['win'] / o['n'], (o['left_down'] - o['left_up'])) for x, o in zip(u, res)}
        return [m[x] for x in items]
    # 1. 每組敵陣目前最好的幾隊（在評估關重打一次）
    J = []
    for l in ids:
        x = [r for r in libd.rows(l) if all(n in have for n in r[0])]; x = sorted(x, key=lambda r: (r[3] < 60 <= T, -r[2]))[:14]
        for r in x:
            t = list(r[0])
            while sum(cost[n] for n in t) > cap: t.pop()
            J.append((l, tuple(t), r[1]))
    if len({l for l, _, _ in J}) < .75 * len(ids): return None
    dk = lambda t: tuple(enc[n] for n in t)
    v = run([(dk(t), s, l) for l, t, s in J], 60, 11); by = collections.defaultdict(list)
    for (l, t, s), (p, m) in zip(J, v): by[l].append((p, m, t, s))
    L = {l: sorted(set(x), key=lambda z: (-z[0], -z[1]))[:max(teams, 5)] for l, x in by.items()}
    v = run([(dk(t), s, l) for l, x in L.items() for _, _, t, s in x], 250, 12); it = iter(v)
    L = {l: sorted(((next(it)[0], t, s) for _, _, t, s in x), key=lambda z: -z[0]) for l, x in L.items()}
    base = {l: x[0][0] for l, x in L.items()}; weak = [l for l in L if base[l] < .97]
    # 2. 粗篩：每個（銘文, 卡）換進弱勢敵陣前幾隊的每個位置
    keys = [(op, n) for op in dict.fromkeys(options) for n in have if R.IID[op] not in B.C[R.CID[n]] and op != have[n] and B.ALLOW[0](op, n)]
    new = {k: R.deck([(k[1], k[0])])[0] for k in keys}; nc = {k: R.cost([new[k]]) for k in keys}

    def variants(key, t, wide=True):
        op, n = key; c0 = sum(cost[x] for x in t); out = []
        if n in t:
            d = tuple(new[key] if x == n else enc[x] for x in t)
            if R.cost(d) <= cap: return [d]
            return [d[:i] + d[i + 1:] for i in range(len(d)) if d[i] != new[key] and R.cost(d[:i] + d[i + 1:]) <= cap]
        if not wide: return []
        d = dk(t); out = [d[:i] + (new[key],) + d[i + 1:] for i in range(len(t)) if c0 - cost[t[i]] + nc[key] <= cap]
        if len(t) < 8 and c0 + nc[key] <= cap: out += [d[:i] + (new[key],) + d[i:] for i in range(len(t) + 1)]
        return out
    A = [(k, l, (d, s, l)) for k in keys for l in weak for _, t, s in L[l][:teams] for d in variants(k, t)]
    v = run([x for _, _, x in A], per, 21); C = collections.defaultdict(list)
    for (k, l, x), z in zip(A, v): C[(k, l)].append((z[0] + .02 * z[1], x))
    keepb = lambda k, l: max((p for p, t, s in L[l] if k[1] not in t), default=0.)      # 不含這張卡的舊隊照樣能用
    rough = {k: sum(max(keepb(k, l), min(1, max((q for q, _ in C[(k, l)]), default=0) - .18)) for l in weak) for k in keys}
    top = sorted(keys, key=lambda k: -rough[k])[:22]
    # 3. 複篩、4. 定案：場數加大，換新種子
    for m, q, n, sd in ((5, 40, 9, 31), (3, 250, 5, 41), (2, 900, 5, 71)):
        A = [(k, l, x) for k in top for l in weak for _, x in sorted(C[(k, l)], key=lambda z: -z[0])[:m]]
        v = run([x for _, _, x in A], q, sd); D = collections.defaultdict(list)
        for (k, l, x), z in zip(A, v): D[(k, l)].append((z[0] + (.02 * z[1] if q < 100 else 0), x))
        C = D; val = {k: sum(max(keepb(k, l), max((p for p, _ in C[(k, l)]), default=0)) for l in weak) for k in top}
        top = sorted(top, key=lambda k: -val[k])[:n]
    st = [l for l in L if l not in weak]                 # 本來就穩的敵陣：換掉舊銘文會不會變差
    A = [(k, l, (d, s, l)) for k in top for l in st if L[l][0][1].count(k[1]) for _, t, s in L[l] for d in variants(k, t, False)[:2]]
    v = run([x for _, _, x in A], 120, 51); D = collections.defaultdict(float)
    for (k, l, x), z in zip(A, v): D[(k, l)] = max(D[(k, l)], z[0])
    rows = []
    for k in top:
        w = {l: max(keepb(k, l), max((p for p, _ in C[(k, l)]), default=0)) for l in weak}
        w.update({l: max(keepb(k, l), D[(k, l)]) if k[1] in L[l][0][1] else base[l] for l in st}); rows.append((sum(w.values()) / len(L), k[0], k[1], have[k[1]], w))
    try: late = json.load(open(R.WORK / 'lateins.json', encoding='utf-8'))
    except Exception: late = dict(own={}, gain={})
    lam = 9 / max(9., 137. - stage)                      # 第 120 關後那 11 組敵陣的權重（相對於眼前這段每關）
    far = lambda n, op: late['gain'].get(n, {}).get(op, 0) / 100 if late['own'].get(n) == have[n] else 0
    # 差不多時優先裝給還沒有銘文的卡，不浪費舊銘文；也別弄壞後段要靠的卡
    score = lambda r: r[0] + (.003 if not r[3] else 0) + lam * far(r[2], r[1])
    rows.sort(key=lambda r: -score(r)); b = sum(base.values()) / len(L)
    if not quiet:
        print('第 %d 關 %d 組，基準 %.1f%%，弱勢 %d 組，%d 萬場 %.0f 秒' % (T, len(L), 100 * b, len(weak), fights // 10000, time.time() - t0))
        for p, op, n, old, w in rows:
            g = sorted(w, key=lambda l: base[l] - w[l]); print('  %.1f%% %s→%s（原%s） %s' % (100 * p, op, n, old or '無', ' '.join('%s%+.0f' % (R.ROG[l].get('name'), 100 * (w[l] - base[l])) for l in g if abs(w[l] - base[l]) > .03)[:150]))
    choose.info = '基準 %.1f%%，弱勢 %d 組，%.0f 秒' % (100 * b, len(weak), time.time() - t0)
    return T, [r[:4] for r in rows] + [(b, '-', '-', '')]


if __name__ == '__main__':
    d = B.load(); st = int(sys.argv[1]); B.limit(d, st)
    choose([tuple(x) for x in d['owned']], sys.argv[2].split(), st, int(sys.argv[3]) if len(sys.argv) > 3 else None, tag='iwt', quiet=False)
