"""隊庫（探地牢助手的核心）：目前持牌對「接下來會遇到的每組敵陣」的好隊與勝率。選卡、選銘文、排隊、後續規劃都查這裡。
評估點＝（敵陣, 關數）：每一段挑幾個固定關數（ANCH）代表，不必每過一關就全部重算。
每一隊記的是「卡＋銘文」，銘文換了或卡沒了就自動不算數；勝率用累計場數算，打越多越準。
花費單位和這週的推關程式一樣是「平均要用掉幾次重置或刷新」（draft.use）。"""
import collections, contextlib, json, math, random, threading, time
import rogsim as R, brain as B, opt, fast, draft, job, kb, names as N

ANCH = {1: (10,), 10: (20, 30), 30: (45, 60), 60: (75, 95, 120), 120: (140, 165, 190, 200), 200: (225, 260, 295, 300), 300: (320, 355, 390, 420)}      # {區段起點（以已過關數算，所以第一段是第 1～10 關）: 代表關數}
SEC = [(a, b, ANCH[a]) for a, b, _ in R.SECTIONS]
use = draft.use
KEEP = 60                                                   # 每個評估點最多留幾隊
_E, _K = {}, {}


def enc(x):
    if x not in _E: _E[x] = R.deck([x])[0]; _K[x] = R.cost([_E[x]])
    return _E[x]


def cost(x): enc(x); return _K[x]


def section(x): return next(k for k, (a, b, _) in enumerate(SEC) if a <= max(1, x - 1) <= b)


def anchor(x):
    A = SEC[section(x)][2]; return next((a for a in A if a >= x), A[-1])


def points(stage, H=36, half=None):
    """從第 stage 關起的 H 關，每個評估點大約會遇到幾次。half＝幾關後只算一半（銘文之後會被換掉，越遠越不值錢）。"""
    w = collections.defaultdict(float)
    for x in range(stage, min(stage + H, SEC[-1][1] + 2)):
        ids = R.level_ids(x)
        for l in ids: w[(l, anchor(x))] += (.5 ** ((x - stage) / half) if half else 1) / len(ids)
    return dict(w)


def shrink(new, old, n):
    """差距小於誤差的往 0 收（plan.shrink 同式）：幾十組敵陣的雜訊加起來會比真正的進步還大。"""
    d = new - old; v = max(.02, old * (1 - old)) * 1.3 / max(1, n); return old + d * d * d / (d * d + v) if d else old


class Srch(fast.Fast):
    """fast.Fast，但先試哪些卡由隊庫的使用率決定。"""
    def __init__(s, owned, stage, lids, C, S, mix=.35, **k): opt.Opt.__init__(s, owned, stage, lids, **k); s.setup(C, S, mix)

    must, m0, maxnew = (), 999, 8                           # must＝隊裡一定要有的卡（清單裡的編號）；第 m0 張以後是還沒拿到的卡，一隊最多 maxnew 張

    def ok(s, t): return all(m in t for m in s.must) and sum(i >= s.m0 for i in t) <= s.maxnew and opt.Opt.ok(s, t)

    def _nb(s, c, k):
        """全部卡都上場時（開局只有 8 張）沒有替補可換：只換順序、兵法，或少帶一張。"""
        if len(s.owned) == 1:
            return {(c[0], sid, c[2]) for sid in s.sids if sid != c[1]}
        if len(c[0]) < len(s.owned): return super()._nb(c, k)
        r = s.rng; out = set()
        for _ in range(k * 4):
            u = list(c[0]); sid = c[1]; a = r.random()
            if a < .4: i, j = r.sample(range(len(u)), 2); u[i], u[j] = u[j], u[i]
            elif a < .75: x = u.pop(r.randrange(len(u))); u.insert(r.randrange(len(u) + 1), x)
            elif a < .82: u.pop(r.randrange(len(u)))
            else: sid = r.choices(s.sids, s.sw)[0]
            if s.ok(tuple(u)): out.add((tuple(u), sid, c[2]))
            if len(out) >= k: break
        return out

    def rand(s):
        if not s.must: return super().rand()
        r = s.rng
        while True:
            t = list(s.must); w = {i: s.pw[i] for i in range(len(s.owned)) if i not in t}
            while w and len(t) < 8:
                i = r.choices(list(w), list(w.values()))[0]; del w[i]
                if s.ok(tuple(t + [i])): t.append(i)
            r.shuffle(t)
            if s.ok(tuple(t)): return (tuple(t), r.choices(s.sids, s.sw)[0], s.gates[0])


def evals(G, q, block, tag):
    """很多組搜尋的候選一次送上手機（批次大，手機才吃得滿）。G＝[(Srch, [候選])]。"""
    D = [(o, c) for o, L in G for c in dict.fromkeys(L) if (c, block) not in o.stat]
    if not D: return
    for (o, c), x in zip(D, R.run([(tuple(o.enc[i] for i in c[0]), c[1], 0, o.stage, o.lids[0]) for o, c in D], q, seed0=1000 + block, tag=tag)):
        o.stat[(c, block)] = (x['win'], x['n']); a = o.stat.setdefault(c, [0, 0]); a[0] += x['win']; a[1] += x['n']; b = o.mar.setdefault(c, [0., 0]); b[0] += (x['left_down'] - x['left_up']) * x['n']; b[1] += x['n']


class Know:
    # 舊檔缺少種子和設定資訊，保留原件，不把無法去重的場數帶入新隊庫。
    F = R.WORK / 'know-v2.json'

    def __init__(s, transient=False):
        s.T = collections.defaultdict(dict)
        s.eff = collections.defaultdict(float)
        s.lock = threading.RLock()
        s.writer = threading.Lock()
        s.dirty = False
        s.wish = {}
        s.visibility = R.visible()
        s.transient = transient or s.visibility[0] is not None
        s.audit = {}
        if not s.transient:
            s.load()

    def load(s):
        try:
            d = json.loads(s.F.read_text(encoding='utf-8'))
        except (FileNotFoundError, json.JSONDecodeError):
            return
        if d.get('config') != R.CONFIG_ID:
            return
        for k, rows in d['T'].items():
            point = tuple(map(int, k.split(',')))
            for team, sid, _, _, _, blocks in rows:
                key = (tuple(map(tuple, team)), sid)
                for seed, (wins, count, margin) in blocks.items():
                    s.record(point, key, int(seed), wins, count, margin)
        s.eff.update({tuple(map(int, k.split(','))): v for k, v in d.get('eff', {}).items()})
        s.audit = {tuple(map(int, k.split(','))): v for k, v in d.get('audit', {}).items()}
        s.dirty = False

    def save(s, force=False):
        if s.transient:
            return
        with s.writer:
            with s.lock:
                if not (s.dirty or force):
                    return
                rows = {'%d,%d' % p: [[t, sid, w, n, m, blocks.copy()]
                        for (t, sid), (w, n, m, blocks) in entries.items()]
                        for p, entries in s.T.items() if entries}
                d = dict(config=R.CONFIG_ID, T=rows,
                         eff={'%d,%d' % p: v for p, v in s.eff.items()},
                         audit={'%d,%d' % p: v for p, v in s.audit.items()})
                s.dirty = False
            try:
                if not job.store(s.F, d):
                    s.dirty = True
            except OSError:
                s.dirty = True
                raise

    def reset(s):
        with s.lock:
            s.T.clear()
            s.eff.clear()
            s.audit.clear()
            s.wish = {}
            s.dirty = True
        s.save(True)

    def audit_seed(s, point):
        # 100～999 留給逐關複驗。回繞時同一批仍然只計一次。
        with s.lock:
            seed = s.audit.get(point, 100)
            s.audit[point] = 100 + (seed - 99) % 900
            s.dirty = True
            return seed

    def record(s, point, key, seed, wins, count, margin):
        """呼叫者持鎖。同一起始種子的較長區間替換短區間，不累加交集。"""
        row = s.T[point].setdefault(key, [0, 0, 0., {}])
        prev_w, prev_n, prev_m = row[3].get(seed, (0, 0, 0.))
        if count <= prev_n:
            return
        total = row[1] + count - prev_n
        row[2] = (row[1] * row[2] + count * margin - prev_n * prev_m) / total
        row[0] += wins - prev_w
        row[1] = total
        row[3][seed] = (wins, count, margin)
        s.dirty = True

    # ---- 打 ----
    @staticmethod
    def fit(t, T):
        """超過統率就從最後一張開始拿掉。"""
        t = tuple(t)
        while sum(map(cost, t)) > R.cap(T): t = t[:-1]
        return t

    def rate(s, items, q, sd=1, tag='kn', keep=True):
        """items＝[((敵陣, 關數), 隊, 兵法)] → [(勝率, 剩牌差)]。同一敵陣、同一 sd 用同一組亂數，新舊可以成對比。keep＝記進隊庫。"""
        if s.visibility != R.visible():
            raise ValueError('眼前敵陣與隊庫的可見資訊不同')
        todo, result = [], {}
        with s.lock:
            for x in dict.fromkeys(items):
                p, t, sid = x
                prev = s.T.get(p, {}).get((t, sid))
                block = prev[3].get(sd) if keep and prev else None
                if block and block[1] == q:
                    result[x] = (block[0] / q, block[2])
                else:
                    todo.append(x)
        if todo:
            jobs = [(tuple(enc(x) for x in t), sid, 0, p[1], p[0]) for p, t, sid in todo]
            outputs = R.run(jobs, q, seed0=sd, tag=tag)
            with s.lock:
                for x, o in zip(todo, outputs, strict=True):
                    p, t, sid = x
                    margin = o['left_down'] - o['left_up']
                    result[x] = (o['win'] / o['n'], margin)
                    if keep:
                        s.record(p, (t, sid), sd, o['win'], o['n'], margin)
                if keep:
                    for p in {x[0] for x in todo}:
                        if len(s.T[p]) > KEEP * 1.5:
                            s.trim(p)
        return [result[x] for x in items]

    def trim(s, p):
        """隊太多就留好的；每種「用到的卡」至少留最好的一隊，之後換卡才有得比。"""
        D = s.T[p]; o = sorted(D, key=lambda k: -s.val(D[k])); keep = dict.fromkeys(o[:KEEP // 2]); seen = {c for t, _ in keep for c, _ in t}
        for k in o[KEEP // 2:]:
            c = {c for c, _ in k[0]} - seen
            if c and len(keep) < KEEP: keep[k] = 1; seen |= c
        s.T[p] = {k: D[k] for k in keep}

    @staticmethod
    def val(v): return (v[0] + .5) / (v[1] + 1) - .4 / (v[1] + 4) ** .5 + .02 * math.tanh(v[2] / 3)      # 場數少的保守估

    # ---- 查 ----
    def top(s, p, own, k=5, new=(), without=None, covered=False):
        """評估點 p 現在湊得齊的好隊 [(勝率, 隊, 兵法, 場數)]。own＝{卡: 銘文}；new＝假設也拿到的卡（沒銘文，已經有的以 own 為準）；without＝不准用的卡。"""
        h = {**{c: '' for c in new}, **own}
        def complete(blocks):
            # 至少一批獨立覆蓋所有版本。sweep 的完整三批中，最後一批有 160 場。
            variants = len(R.variants(p[0], R.seen_slots(p[0])))
            return any((n >= 208 if seed == -1 else n >= variants and
                        len(R.allocation(p[0], R.seen_slots(p[0]), n, seed)) == variants)
                       for seed, (_, n, _) in blocks.items())

        with s.lock:
            L = [(s.val(v), v[0] / v[1], t, sid, v[1]) for (t, sid), v in s.T.get(p, {}).items()
                 if v[1] and all(h.get(c) == i for c, i in t)
                 and (without is None or all(c != without for c, _ in t))
                 and (not covered or complete(v[3]))]
        L.sort(key=lambda x: -x[0]); return [x[1:] for x in L[:k]]

    def best(s, p, own, **k): r = s.top(p, own, 1, **k); return r[0] if r else (0., (), 0, 0)

    def base(s, pts, own, **k): return {p: s.best(p, own, **k) for p in pts}

    def cover(s, p, own, k=2, gap=.3, more=14):
        """前 k 隊，加上每張沒被用到的卡自己最好的一隊（勝率差 gap 以內）。回傳 {(隊, 兵法): 要拿它試的卡}。"""
        A = s.top(p, own, 999); out = {}; seen = set()
        for i, r in enumerate(A):
            if i >= k and r[0] < A[0][0] - gap or len(out) >= more: break
            c = {c for c, _ in r[1]}
            if i < k: out[(r[1], r[2])] = c
            elif c - seen: out[(r[1], r[2])] = c - seen
            seen |= c
        return out

    def spend(s, pts, b): return sum(w * use(b[p][0]) for p, w in pts.items())

    def usage(s, own, pts, k=3):
        """好隊裡各卡、各兵法出現的比例（難的評估點算多一點）。"""
        C, S = collections.Counter(), collections.Counter()
        for p, w in pts.items():
            for r in s.top(p, own, k): z = w * (.3 + use(r[0])); S[r[2]] += z; [C.update({c: z}) for c, _ in r[1]]
        z = sum(C.values()) / 8 or 1; return collections.Counter({c: v / z for c, v in C.items()}), S

    # ---- 更新 ----
    def sync(s, own, pts, tag='kn', q=60):
        """換過銘文、拿到新卡以後：原本的好隊改成現在的銘文重打，配不起來的舊隊丟掉（不然會一直占名額）。"""
        X = []; old = lambda t: any(own.get(c) != i for c, i in t)
        for p in pts:
            with s.lock: D = list(s.T.get(p, {}).items())
            D = sorted((x for x in D if old(x[0][0]) and all(c in own for c, _ in x[0][0])), key=lambda x: -s.val(x[1]))[:10]
            for (t, sid), v in D:
                u = s.fit([(c, own[c]) for c, _ in t], p[1])
                if u and (u, sid) not in s.T[p]: X.append((p, u, sid))
        X = list(dict.fromkeys(X)); s.rate(X, q, 31, tag)
        with s.lock:
            for p in list(s.T):
                L = [k for k in s.T[p] if old(k[0])]
                if L and (p in pts or p[1] < min(q[1] for q in pts) - 40): [s.T[p].pop(k) for k in L]; s.dirty = True
        return len(X)

    def lend(s, own, pts, tag='kn', q=16, need=.97):
        """別的評估點的好隊借來試：同一敵陣別的關數、同一關數別的敵陣。"""
        A = {p: [(x[1], x[2]) for x in s.top(p, own, 3)] for p in list(s.T)}; X = []
        for p in pts:
            if s.best(p, own)[0] >= need: continue
            near = [y for r, v in A.items() if r != p and (r[0] == p[0] or abs(r[1] - p[1]) <= 25) for y in v]; X += [(p, s.fit(t, p[1]), sid) for t, sid in dict.fromkeys(near)]
        X = [x for x in dict.fromkeys(X) if x[1] and (x[1], x[2]) not in s.T[x[0]]]
        if not X: return 0
        z = s.rate(X, q, 32, tag, keep=False); by = collections.defaultdict(list); [by[x[0]].append((a + .02 * m, x)) for x, (a, m) in zip(X, z)]
        s.rate([x for v in by.values() for _, x in sorted(v, key=lambda y: -y[0])[:4]], 120, 33, tag); return len(X)

    def grow(s, own, p, secs, C=None, S=None, tag='kg', new=(), maxnew=8, must=(), seeds=()):
        """替評估點 p 找更好的隊，存進隊庫。new＝假設拿到的新卡（一隊最多 maxnew 張）；must＝一定要用的卡。回傳找到的最好勝率。"""
        L = list(own.items()) + [(c, '') for c in new if c not in own]; pos = {x: i for i, x in enumerate(L)}
        if C is None: C, S = s.usage(own, {p: 1})
        o = Srch(L, p[1], [p[0]], collections.Counter(C), S, tag=tag); ix = {c: i for i, (c, _) in enumerate(L)}; o.must = tuple(ix[c] for c in must); o.m0, o.maxnew = len(own), maxnew; o.rng.seed(time.time_ns())
        sd = [(tuple(pos[x] for x in t), sid, 0) for _, t, sid, _ in s.top(p, own, 12, new=new)] + [(tuple(pos[x] for x in s.fit(t, p[1])), sid, 0) for t, sid in seeds if all(x in pos for x in t)]
        if not must and (len(sd) < 6 or s.best(p, own)[0] < .93): h = dict(L); sd += [(tuple(pos[x] for x in s.fit(t, p[1])), sid, 0) for t, sid in kb.seeds(h, p[0], p[1], C)]
        sd = [c for c in dict.fromkeys(sd) if o.ok(c[0])]
        try: o.search(seeds=sd, wide=50 if sd else 240, secs=secs, final=120)
        except job.Halt:
            if not o.stat: raise
        with (job.NOW.last() if job.NOW and not getattr(job.TL, 'bg', False) else contextlib.nullcontext()):
            T = [c for c in o.top(10) if o.stat[c][1] >= 100] or o.top(6); z = s.rate([(p, tuple(L[i] for i in c[0]), c[1]) for c in T], 160, 41, tag); s.eff[p] += secs
        return max(a for a, _ in z) if z else 0.

    def put(s, p, o, L, k=6, least=40):
        """搜尋物件 o 裡最好的 k 隊存進隊庫（L＝編號 → (卡, 銘文)）。"""
        with s.lock:
            for c in [c for c in o.top(3 * k) if o.stat[c][1] >= least][:k]:
                t = (tuple(L[i] for i in c[0]), c[1])
                # sweep 固定三輪依序使用 1000、1001、1002，同一隊只保留最長前綴。
                w, n = o.stat[c]
                s.record(p, t, -1, w, n, o.mar[c][0] / max(1, o.mar[c][1]))
            if len(s.T[p]) > KEEP * 1.5: s.trim(p)

    def sweep(s, G, rounds=4, cand=36, first=60, tag='sw', C=None, S=None, mix=.4, stop=.985, watch=None, end=0):
        """同時替很多組（持牌, 評估點）找隊，每輪一批送上手機，全部一起進步。G＝[(own, 評估點, 起點 [(隊, 兵法)])]；已經到 stop 的組提早不算。"""
        O = []
        for own, p, seeds in G:
            L = list(own.items()); pos = {x: i for i, x in enumerate(L)}; c, u = (C, S) if C else s.usage(own, {p: 1}); o = Srch(L, p[1], [p[0]], collections.Counter(c), u, mix=mix, tag=tag); o.rng.seed(time.time_ns()); O.append((o, p, L))
            z = [(r[1], r[2]) for r in s.top(p, own, 8)] + list(seeds)
            if len(z) < 6 or s.best(p, own)[0] < .93: z += [(s.fit(t, p[1]), sid) for t, sid in kb.seeds(own, p[0], p[1], c)]
            z = [(tuple(pos[x] for x in t), sid, 0) for t, sid in z if all(x in pos for x in t)]; o.seeds = [x for x in dict.fromkeys(z) if o.ok(x[0])]
        go = lambda: [x[0] for x in O if not any(o_v[0] / o_v[1] >= stop for o_v in [x[0].stat[c] for c in x[0].top(1)] if o_v[1] >= 40)]
        evals([(o, o.seeds + [o.rand() for _ in range(first if not o.seeds else first // 2)]) for o, _, _ in O], 8, 0, tag); evals([(o, o.top(5)) for o, _, _ in O], 40, 1, tag)
        for r in range(rounds):
            A = go()
            if not A or end and time.time() > end: break
            X = []
            for o in A: B_ = o.base(4); X.append((o, set().union(*[o.neighbors(c, max(5, int(cand / (q + 1.5)))) for q, c in enumerate(B_)])))
            evals([(o, list(v)) for o, v in X], 8, 0, tag); evals([(o, o.top(5)) for o in A], 40, 1, tag)
            for o, p, L in O: s.put(p, o, L)
            if watch: watch()
        evals([(o, o.top(2)) for o, _, _ in O], 160, 2, tag); [s.put(p, o, L) for o, p, L in O]
        with s.lock:
            for _, p, _ in O:
                s.eff[p] += 2
        return [x[0] for x in O]

    def insert(s, own, pts, cards, tag='kv', rough=6, teams=2, j=None):
        """把每張 cards（沒在好隊裡的、或還沒拿到的）放進各評估點前幾隊的每個位置，留下最好的，記進隊庫。"""
        X = []
        for p in pts:
            for r in s.top(p, own, teams):
                t = r[1]; c0 = sum(map(cost, t)); cap = R.cap(p[1]); have = {c for c, _ in t}
                for c in cards:
                    if c in have: continue
                    x = (c, own.get(c, '')); k = cost(x); V = [t[:i] + (x,) + t[i + 1:] for i in range(len(t)) if c0 - cost(t[i]) + k <= cap]
                    if len(t) < 8 and c0 + k <= cap: V += [t[:i] + (x,) + t[i:] for i in range(len(t) + 1)]
                    X += [(p, c, v, r[2]) for v in V]
        for n, q, m in ((rough, 50, 4), (48, 51, 2), (200, 52, 0)):
            Y = [(p, t, sid) for p, c, t, sid in X]; z = s.rate(Y, n, q, tag, keep=n >= 48)
            if not m: break
            by = collections.defaultdict(list); [by[(x[0], x[1])].append((a + .02 * g, x)) for x, (a, g) in zip(X, z)]; X = [x for v in by.values() for _, x in sorted(v, key=lambda y: -y[0])[:m]]
        return len(X)
