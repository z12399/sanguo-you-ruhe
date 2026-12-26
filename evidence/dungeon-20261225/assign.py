"""第二段：每組敵陣已經各自放開找到幾支好隊（freeclimb.py、plan.json 等），決定每張卡最後裝哪個銘文，讓全部敵陣合計用掉的重置＋刷新最少。
一次一包的收法（plan.py 的 judge）會被先收的包卡住；這裡把所有隊攤開一起配：
1. 每支隊量「某張卡改裝別隊要的銘文，勝率變多少」（單張替換，兩關平均），整隊用勝算相加近似；
2. 模擬退火挑配置：每張卡一個銘文，目標＝全部敵陣的預期次數；同時抽幾組「有些缺件沒拿到」的情境一起平均，偏好少了幾樣也不會垮的配置；
   每輪退火完，選中的配置真的打一次來修正近似，再退火，反覆 12 輪；
3. 前幾名用真的模擬（plan.Plan）複驗，比現在的計畫省才寫進 plan.json，plan.py 接著打磨。
量過的數字存 WORK/assign-cache.json，重跑只補新的。用法：SG_CORES=big SG_BG=1 python assign.py [退火秒數 60] [try＝只算不寫]"""
import collections, json, math, os, random, shutil, sys, time
import numpy as np
import rogsim as R, brain as B, draft, target, polish, plan, plansearch, climb

QI, QC, NS = .95, .95, 10                                   # 缺的銘文、缺的卡到第 300 多關時已經拿到的機率；抽幾組情境
CF = R.WORK / ('assign-cache-%d-%d.json' % plan.TPS); say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)
lg = lambda p, n: math.log((p * n + .5) / (n - p * n + .5))


class Meter:
    def __init__(s):
        try: s.c = json.load(open(CF, encoding='utf-8'))
        except Exception: s.c = {}
    @staticmethod
    def key(l, t, sid): return '%d|%d|%s' % (l, sid, '、'.join('%s[%s]' % x for x in t))
    def __call__(s, X, q):
        """X＝[(敵陣, ((卡, 銘文), …), 兵法)]，每關打 q 場；量過而且場數夠的直接用。回傳兩關平均勝率。"""
        U = [x for x in dict.fromkeys(X) if s.c.get(s.key(*x), (0, 0))[1] < q * len(plan.TPS)]
        for i in range(0, len(U), 300):
            climb.idle(); V = U[i:i + 300]; z = R.run([(tuple(polish.enc(y) for y in t), sid, 0, T, l) for T in plan.TPS for l, t, sid in V], q, seed0=4100 + q, tag='as')
            for j, x in enumerate(V): w = [z[j + k * len(V)] for k in range(len(plan.TPS))]; s.c[s.key(*x)] = (plan.eff([y['win'] / y['n'] for y in w]), sum(y['n'] for y in w))
        if U: f = CF.with_suffix('.tmp'); f.write_text(json.dumps(s.c, ensure_ascii=False), encoding='utf-8'); f.replace(CF)
        return [s.c[s.key(*x)][0] for x in X]


def lines(f):
    try: return [json.loads(x) for x in open(R.WORK / f, encoding='utf-8') if x.endswith('\n')]
    except OSError: return []


def gather(s, m, hard=13, easy=7):
    """每組敵陣的候選隊（帶銘文）。難的多留幾支，留下的彼此至少差兩張卡或三個銘文。"""
    G = collections.defaultdict(dict); ok = lambda t: all(n in s.a and (not i or i in R.IID and R.IID[i] not in B.C[R.CID[n]]) for n, i in t) and len({n for n, _ in t}) == len(t); put = lambda l, t, sid: l in s.wt and ok(t) and G[l].setdefault((tuple(t), sid), 1)
    for l, p, t, sid, *_ in lines('free.jsonl'): put(l, [tuple(x) for x in t], sid)
    for x in lines('target.jsonl') + lines('core-found.jsonl'): put(x['l'], [tuple(y) for y in x['team']], x['sid'])
    for l, p, t, sid, ch in lines('plan-found.jsonl'): all(n in s.a for n in t) and put(l, [(n, ch.get(n, s.a[n])) for n in t], sid)
    for l in s.wt:
        for t, sid in s.sh[l]: put(l, [(n, s.a[n]) for n in t], sid)
        for r in draft.own_rows([(n, i) for n, i in s.now.items()], l, 10): put(l, [(n, s.now[n]) for n in r[0] if n in s.now], r[1])
    out = {}
    for l, v in G.items():
        X = [x for x in v if sum(R.cost([polish.enc(y)]) for y in x[0]) <= s.cap]; z = m([(l, *x) for x in X], 20); o = [x for _, x in sorted(zip(z, X), key=lambda y: -y[0])][:30]; z = m([(l, *x) for x in o], 120); o = sorted(zip(z, o), key=lambda y: -y[0]); keep = []; k = hard if o[0][0] < .93 else easy
        for p, x in o:
            if p >= .12 and all(len(set(n for n, _ in x[0]) ^ set(n for n, _ in y[0])) >= 4 or len(set(x[0]) ^ set(y[0])) >= 6 for _, y in keep): keep.append((p, x))
            if len(keep) >= k: break
        own = next(((p, x) for p, x in o if all(s.now.get(n) == i for n, i in x[0])), None)      # 現在就裝好的那支也留著當底
        if own and own not in keep: keep.append(own)
        out[l] = keep
    return out


class Model:
    """每支隊（敵陣、卡名順序、兵法）有一到多個「量過的點」（那時的銘文＋真的勝率）和單張替換表。預測某個配置：取銘文差最少的那個點，再把差的幾張用勝算相加。
    只用一個點外推會嚴重高估：2026-12-26 第一版估 9.9 次、真的打 15.3 次，因為整套湊好的隊同時換三四張就垮了。所以每輪退火後把選中的隊照那個配置真的打一次，當成新的點加進來（fix）。"""
    def __init__(s, pl, G, m, q=80):
        s.pl, s.m = pl, m; s.L = sorted(G); K = [(l, t, sid) for l in s.L for _, (t, sid) in G[l]]; O = collections.defaultdict(dict)
        for n in {n for _, t, _ in K for n, _ in t}: O[n][pl.now.get(n, '')] = 1; O[n][pl.a[n]] = 1
        for _, t, _ in K:
            for n, i in t: O[n][i] = 1
        s.O = {n: list(v) for n, v in O.items()}; s.N = sorted(s.O); s.ix = {n: k for k, n in enumerate(s.N)}; s.mo = max(map(len, s.O.values())); s.nowi = np.array([s.O[n].index(pl.now.get(n, '')) for n in s.N]); s.isnew = np.array([n not in pl.now for n in s.N]); s.w = np.array([pl.wt[l] for l in s.L])
        p0 = m(K, 300); X = [(l, t[:j] + ((n, o),) + t[j + 1:], sid) for l, t, sid in K for j, (n, i) in enumerate(t) for o in s.O[n] if o != i]; say('候選 %d 隊、%d 張卡、%d 個單張替換要量' % (len(K), len(s.N), len(X))); z = iter(m(X, q)); s.A = collections.OrderedDict()
        for k, (l, t, sid) in enumerate(K):
            b = lg(p0[k], 600); D = np.zeros((8, s.mo))
            for j, (n, i) in enumerate(t):
                for h, o in enumerate(s.O[n]):
                    if o != i: D[j, h] = lg(next(z), 2 * q) - b
            s.A.setdefault((l, tuple(n for n, _ in t), sid), []).append((b, D, [s.O[n].index(i) for n, i in t]))
        rng = np.random.default_rng(7); s.have = rng.random((NS, len(s.N), s.mo)) < QI; s.havec = rng.random((NS, len(s.N))) < QC; s.have[0] = True; s.havec[0] = True; s.pen = .15 * np.maximum(0, np.arange(10) - 1.); s.ek, s.ee = 20., 20 * .12; s.build()      # 第 0 組＝全部拿到

    def build(s):
        s.H = sorted(s.A, key=lambda h: s.L.index(h[0])); R0 = [(h, *a) for h in s.H for a in s.A[h]]; k = len(R0); s.B = np.array([r[1] for r in R0]); s.D = np.stack([r[2] for r in R0]); s.card = np.full((k, 8), -1); s.at = np.zeros((k, 8), int)
        for q, (h, _, _, o) in enumerate(R0): s.card[q, :len(o)] = [s.ix[n] for n in h[1]]; s.at[q, :len(o)] = o
        s.mask = s.card >= 0; s.card0 = np.where(s.mask, s.card, 0); c = np.cumsum([0] + [len(s.A[h]) for h in s.H]); s.s1 = c[:-1]; s.s2 = np.array([next(q for q, h in enumerate(s.H) if h[0] == l) for l in s.L]); s.kk, s.jj = np.arange(k)[:, None], np.arange(8)[None, :]

    @staticmethod
    def use(p): return np.minimum((1 - p) / np.maximum(p, 1e-3), 1.2) + .02 * (1 - p) + draft.SOFT * np.maximum(0, .45 - p)

    def p(s, st, sc=None):
        """配置 st（每張卡的選項）在每組情境下，每支隊的勝率 (情境, 隊)。"""
        r = slice(None) if sc is None else slice(sc, sc + 1); hv = s.have[r][:, np.arange(len(s.N)), st] | (st == s.nowi)[None]; S = np.where(hv, st[None], s.nowi[None])[:, s.card0]; mis = ((S != s.at[None]) & s.mask[None]).sum(2); d = s.D[s.kk[None], s.jj[None], S]; no = (s.isnew[None] & ~s.havec[r])[:, s.card0]
        x = np.clip(s.B[None] + np.where(s.mask[None], d, 0).sum(2) - s.pen[np.minimum(mis, 9)], -8, 8); m = np.minimum.reduceat(mis * 1000. + x, s.s1, axis=1); x = m - 1000 * np.rint(m / 1000) - 4 * (np.where(s.mask[None], no, False).sum(2))[:, s.s1]; return 1 / (1 + np.exp(-x))

    def J(s, st, full=False):
        u = np.minimum.reduceat(s.use(s.p(st)), s.s2, axis=1) @ s.w; miss = (st != s.nowi).sum(); v = .4 * u[0] + .6 * u[1:].mean() + s.lack(st)
        return (v, u[0], int(miss)) if full else v

    def lack(s, st):
        """還缺的銘文要等多久的代價（同一種要好幾份就越來越貴）。"""
        return plan.lack(s.O[n][st[k]] for k, n in enumerate(s.N) if st[k] != s.nowi[k])

    def mis(s, i, st):
        """配置 st 下，隊 i 離最近的量過的點差幾張。"""
        h = s.H[i]; return min(sum(k != st[s.ix[c]] for c, k in zip(h[1], y[2])) for y in s.A[h])

    def dump(s, starts, steps, seed, hot=.5, cold=.004):
        """寫成 anneal.c 的輸入檔。"""
        n = len(s.N); w = lambda *x: ' '.join(map(str, x)); o = [w(n, len(s.L), len(s.H), sum(len(s.A[h]) for h in s.H), NS, plan.LI, draft.SOFT, steps, len(starts), hot, cold, seed), w(*('%.4f' % x for x in s.pen))]
        ty = {i: k for k, i in enumerate(sorted({i for v in s.O.values() for i in v if i}))}; o.append(w(len(ty), *('%.4f' % x for x in (plan.CK + plan.CK[-1:] * 8)[:8]))); o += [w(len(s.O[c]), s.nowi[k], int(s.isnew[k]), *(-1 if j == s.nowi[k] or not i else ty[i] for j, i in enumerate(s.O[c]))) for k, c in enumerate(s.N)] + [w(*('%.5f' % x for x in s.w))]
        for q in range(NS): o.append(' '.join(w(int(s.havec[q, k]), *(int(x) for x in s.have[q, k, :len(s.O[c])])) for k, c in enumerate(s.N)))
        for h in s.H:
            o.append(w(s.L.index(h[0]), len(h[1]), len(s.A[h]), *(s.ix[c] for c in h[1])))
            for b, D, at in s.A[h]: o.append('%.4f ' % b + ' '.join(w(at[j], *('%.4f' % x for x in D[j, :len(s.O[c])])) for j, c in enumerate(h[1])))
        return '\n'.join(o + [w(*st, t) for st, t in starts]) + '\n'

    def fast(s, starts, steps, seed):
        """手機上的 C 版退火（anneal.c）。starts＝[(起點, 起始溫度；0＝預設)] → [(目標值, 配置)]，好的在前。"""
        import subprocess
        f = R.WORK / ('anneal-%d.txt' % os.getpid()); f.write_text(s.dump(starts, steps, seed), encoding='utf-8'); d = R.DEST; subprocess.run([*R.ADB, 'push', str(f), d + '/' + f.name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        g = 'cd %s; for i in %s; do nice -n %s taskset %s ./anneal %s %s.out$i $i || echo bad & done; wait; echo rc=0; cat %s.out?; rm -f %s %s.out?' % (d, ' '.join(map(str, range(len(starts)))), os.environ.get('SG_NICE', '3'), {'big': 'f0', 'little': '0f'}.get(R.CORES, 'ff'), *[f.name] * 5)      # 每個起點一顆核心
        r = subprocess.run([*R.ADB, 'shell', g], capture_output=True, text=True, timeout=600).stdout.replace('\r', '').split('\n'); f.unlink()
        if not r[0].startswith('rc=0'): raise RuntimeError('anneal: ' + ' '.join(r)[:200])
        return sorted(((float(x.split()[0]), np.array(list(map(int, x.split()[3:])))) for x in r[1:] if x.strip()), key=lambda y: y[0])

    def conf(s, st): return {n: s.O[n][st[k]] for k, n in enumerate(s.N)}

    def fix(s, st, top=3, q=200):
        """把配置 st 下每組敵陣預測最好的幾隊真的打一次，記成新的點。回傳 (改正前估的次數, 真的次數)。"""
        P = s.p(st, 0)[0]; a = s.conf(st); X = []
        for k, l in enumerate(s.L):
            I = [i for i, h in enumerate(s.H) if h[0] == l]; X += sorted(I, key=lambda i: -P[i])[:top]
        z = s.m([(s.H[i][0], tuple((n, a[n]) for n in s.H[i][1]), s.H[i][2]) for i in X], q); best = {}; n = 0; mi = [s.mis(i, st) for i in X]
        for i, p in zip(X, z):
            h = s.H[i]; o = [s.O[c].index(a[c]) for c in h[1]]; best[h[0]] = max(best.get(h[0], 0), p)
            if any(o == y[2] for y in s.A[h]): continue
            b, D, o0 = min(s.A[h], key=lambda y: sum(u != v for u, v in zip(y[2], o))); D2 = D.copy()
            for j in range(len(o)): D2[j] = D[j] - D[j, o[j]]
            s.A[h].append((lg(p, 2 * q), D2, o)); n += 1
        e = float(np.minimum.reduceat(s.use(s.p(st, 0)), s.s2, axis=1)[0] @ s.w)
        for i, p, m in zip(X, z, mi):                       # 差 m 張的預測平均高估多少勝算 → 之後照張數扣（選中的本來就偏高估，所以拿它們來校正正好）
            if m: s.ek += m * m; s.ee += m * (lg(min(.9995, max(.0005, P[i])), 1e9) + s.pen[min(m, 9)] - lg(p, 2 * q))
        s.pen = max(.05, s.ee / s.ek) * np.arange(10.); s.build(); return e, float(sum(w * s.use(np.array(best[l])) for l, w in zip(s.L, s.w))), n

    def anneal(s, secs, seed, st=None, hot=.6):
        rng = random.Random(seed); st = np.array([s.O[n].index(s.pl.a[n]) for n in s.N]) if st is None else st.copy(); cur = s.J(st); best = (cur, st.copy()); t0 = time.time(); C = [k for k, n in enumerate(s.N) if len(s.O[n]) > 1]; it = 0
        while (f := (time.time() - t0) / secs) < 1:
            it += 1; T = hot * (.01 / hot) ** f; new = st.copy()
            if rng.random() < .35:                          # 整支隊的銘文一次換上
                h = s.H[rng.randrange(len(s.H))]; o = rng.choice(s.A[h])[2]
                for n, i in zip(h[1], o):
                    if rng.random() < .85: new[s.ix[n]] = i
            else:
                for _ in range(rng.choice((1, 1, 1, 2))): k = rng.choice(C); new[k] = rng.randrange(len(s.O[s.N[k]]))
            if (new == st).all(): continue
            v = s.J(new)
            if v < cur or rng.random() < math.exp((cur - v) / T):
                st, cur = new, v
                if v < best[0] - 1e-9: best = (v, st.copy())
        v, st = best                                        # 收尾：逐張試到沒有更好
        while True:
            c = [(s.J(np.where(np.arange(len(st)) == k, h, st)), k, h) for k in C for h in range(len(s.O[s.N[k]])) if h != st[k]]; b = min(c)
            if b[0] >= v - 1e-6: break
            v, k, h = b; st = st.copy(); st[k] = h
        return v, st, it


def real(s, a, teams, q=(40, 500)):
    """真的模擬：配置 a 下每組敵陣最好的隊與總次數。"""
    s.a = {**s.a, **a}
    for l, t, sid in teams: s.add(l, [n for n, _ in t], sid)
    s.refresh(q); return s.J(s.cur(), s.a)


def main(secs, write, rounds=30):
    t0 = time.time(); s = plansearch.load(); s.wt = {l: s.full(l) for l in s.wt if l < plan.H}; a0 = dict(s.a); m = Meter(); G = gather(s, m); say('收集隊伍 %.0f 秒：' % (time.time() - t0) + ' '.join('%s %s' % (plan.name(l), '/'.join('%.0f' % (100 * p) for p, _ in v[:5])) for l, v in sorted(G.items(), key=lambda z: z[1][0][0])[:16])); M = Model(s, G, m); st0 = np.array([M.O[n].index(s.a[n]) for n in M.N]); e, r, _ = M.fix(st0, 4); say('量完 %.0f 秒；現在的計畫：估 %.1f、真的 %.1f 次' % (time.time() - t0, e, r)); C = [(r + plan.LI * int((st0 != M.nowi).sum()), st0)]
    dry = 0; bestv = C[0][0]
    for k in range(rounds):
        climb.idle(); C.sort(key=lambda x: x[0]); V = M.fast([(C[0][1], 0), (C[0][1], .12), (C[min(1, len(C) - 1)][1], .25), (st0, 0)], int(secs * 1e3), k + int(t0) % 9999); out = []
        for v, st in V[:3]:                                 # 前三個不重複的配置真的打一次，當成新的點
            if any((st == x[1]).all() for x in C): continue
            e, r, n = M.fix(st); C.append((r + M.lack(st), st)); out.append('%.2f→%.2f' % (e, r))
        b = min(x[0] for x in C); say('  第%d輪 估→真的：%s；目前最好 %.2f（每差一張扣 %.2f）' % (k + 1, '、'.join(out) or '沒有新的', b, M.pen[1])); dry = 0 if b < bestv - .02 else dry + 1; bestv = min(b, bestv)
        if dry >= 7: break
    C.sort(key=lambda x: x[0]); T = [(h[0], tuple((n, '') for n in h[1]), h[2]) for h in M.H]; a1 = a0; s = plansearch.load(); a0 = dict(s.a); base = real(s, a0, T)      # 重新讀計畫：這段時間 plan.py 可能又有進步，用最新的當底
    old = s.cur(); say('完整模擬：現在的計畫 %.2f 次' % base); best = None; seen = set()
    for v, st in C:
        k = tuple(st)
        if k in seen or (st == st0).all(): continue
        seen.add(k); climb.idle(); a = {n: i for n, i in M.conf(st).items() if i != a1.get(n, '') or i == a0.get(n, '')}; j = real(s, {**a0, **a}, T); say('  配置 %.2f → 完整模擬 %.2f 次' % (v, j))
        if best is None or j < best[0]: best = (j, a)
        if len(seen) >= 3: break
    j, a = best; j = real(s, {**a0, **a}, T); new = s.cur(); ch = {n: i for n, i in s.a.items() if i != a0.get(n, '')}
    say('最好：%.2f → %.2f 次；換 %d 樣：%s' % (base, j, len(ch), ' '.join('%s[%s←%s]' % (n, i, a0.get(n, '')) for n, i in ch.items()))); say('  各敵陣：' + ' '.join('%s %.0f→%.0f' % (plan.name(l), 100 * old[l][0], 100 * new[l][0]) for l in sorted(new, key=lambda l: new[l][0]) if l in old and (new[l][0] < .9 or abs(new[l][0] - old[l][0]) > .04)))
    if write and j < base - .15:
        shutil.copy(plan.F, plan.F.with_name('plan-before-assign.json')); N = s.need(); bad = [x for x in N if x[0] == '銘' and x[3] < plan.LI]
        for x in bad: s.a[x[2]] = s.now.get(x[2], '')
        s.J0 = json.load(open(plan.F, encoding='utf-8')).get('J0', base); s.refresh(); s.log.append('assign %.1f→%.1f' % (base, j)); N = [x for x in N if x not in bad]; s.save(N); s.save(keep=s.keeps()); say('寫入 plan.json：%.2f 次，缺 %d 樣，最值錢：' % (s.J(s.cur(), s.a), len(N)) + '、'.join('%s %.2f' % ('＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1]), x[3]) for x in N[:20]))
    say('共 %.0f 秒' % (time.time() - t0))


if __name__ == '__main__': main(float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != 'try' else 60, 'try' not in sys.argv[1:])
