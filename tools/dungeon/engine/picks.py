"""探地牢助手的計算：銘文 5 選 1、選卡（8 選 2、5 選 1）、這關打誰、後續規劃。開局 20 選 8 在 open8.py。
每個函式吃 job.Job（進度條、「不等了」）和 know.Know（隊庫），回傳給網頁的 dict：卡和銘文用設定檔的簡體名當鍵，說明文字是繁體。
分數單位都是「平均要用掉幾次重置或刷新」，少用一次大約等於最後多推五、六關。"""
import collections, itertools, json, math, time
import rogsim as R, brain as B, draft, job, know, names as N
from know import use

LATE = draft.LATE                                           # 每張卡在第 120 關以後好隊裡的常用程度（0～1）
try: LINS = json.loads((R.data('fp125ins.json')).read_text(encoding='utf-8'))
except Exception: LINS = {}


def horizon(stage, card=False): return (40 if card else 14) if stage <= 10 else (40 if card else 20) if stage <= 20 else (45 if card else 30) if stage <= 50 else (50 if card else 40) if stage <= 100 else 60
def late(c): return LATE.get(c, .1)
def kappa(stage): return 1.5 if stage <= 60 else 2. if stage <= 100 else 2.5      # 常用程度 1.0 的卡，早一點拿到大約省幾次


def late_ins(c, i):
    """這張卡配這個銘文在第 120 關以後好隊裡的比重（0～1）。"""
    v = LINS.get(c) or {}; return late(c) * v.get(i, 0) / max(1e-9, max(v.values())) if v else 0.


def ready(K, own, pts, secs, j=None, need=.97, par=3):
    """讓隊庫跟上目前持牌：換過銘文的重打、跟別的敵陣借、還是弱的現場找 secs 秒。"""
    try:
        K.sync(own, pts); K.lend(own, pts, need=need); end = time.time() + secs
        while time.time() < end and not (j and j.over()):
            b = K.base(pts, own); W = sorted(((w * max(0, use(b[p][0]) - .03) / (1 + K.eff[p] / 8), p) for p, w in pts.items() if b[p][0] < need), reverse=True)[:par]
            if not W: break
            C, S = K.usage(own, pts); t = max(2.5, min(6, end - time.time()))
            with job.pool(par) as ex: list(ex.map(lambda a: K.grow(own, a[1][1], t, C, S, tag='kr%d' % a[0]), enumerate(W)))
            K.lend(own, [p for p in pts if b[p][0] < .8], need=need)      # 剛找到的好隊馬上借給還弱的（一開始隊庫是空的，這樣補得快）
            if j: j.best = '%d 組敵陣平均勝率 %.1f%%' % (len({p[0] for p in pts}), 100 * avg(K, pts, own))
    except job.Halt: pass


def avg(K, pts, own, **k): b = K.base(pts, own, **k); return sum(w * b[p][0] for p, w in pts.items()) / sum(pts.values())


def helped(pts, a, b, k=4):
    """哪幾組敵陣差最多：[[敵陣, 關數, 原本, 之後]]（同一敵陣取差最多的那個關數）。"""
    m = {}
    for p in pts:
        d = (use(a[p][0]) - use(b[p][0])) * pts[p]
        if abs(d) > .004 and abs(d) > abs(m.get(p[0], (0,))[0]): m[p[0]] = (d, p[1], round(a[p][0], 3), round(b[p][0], 3))
    return [[l, *v[1:]] for l, v in sorted(m.items(), key=lambda x: -x[1][0])[:k] if v[0] > 0], [[l, *v[1:]] for l, v in sorted(m.items(), key=lambda x: x[1][0])[:2] if v[0] < 0]


def say_foes(h): return '、'.join('%s %.0f→%.0f%%' % (N.foe(l), 100 * a, 100 * b) for l, _, a, b in h)


# ---------------------------------------------------------------- 銘文 5 選 1
INS_STEPS = [('整理現有的好隊', 8), ('五個銘文裝到每張卡上試打', 14), ('前幾名用更多場比', 14), ('最後複驗', 10)]


def pick_ins(j, K, own, opts, stage, deployed=()):
    """own＝{卡: 銘文}；deployed＝上一場出戰的卡（裝了會超過統率的，遊戲不給裝）。"""
    deployed = [c for c in deployed if c in own]
    pts = know.points(stage, horizon(stage)); room = R.cap(max(1, stage - 1)) - sum(know.cost((c, own[c])) for c in deployed)
    ban = lambda i, c: own[c] == i or R.IID[i] in B.C[R.CID[c]] or (c in deployed and know.cost((c, i)) - know.cost((c, own[c])) > room)
    j.step(0); ready(K, own, pts, 0 if stage <= 3 else 6, j); base = K.base(pts, own); total = K.spend(pts, base); combos = [(i, c) for i in opts for c in own if not ban(i, c)]

    def variants(keep, cov):
        """把組合套進各評估點的隊：[(評估點, 隊, 兵法, 組合)]；超過統率就拿掉一張（最後那張、或最便宜的那張）。"""
        X = []
        for p, D in cov.items():
            for (t, sid), cs in D.items():
                for i, c in keep:
                    if c not in cs: continue
                    u = tuple((a, i if a == c else b) for a, b in t)
                    if sum(map(know.cost, u)) <= R.cap(p[1]): X.append((p, u, sid, (i, c))); continue
                    for q in {len(u) - 1, min(range(len(u)), key=lambda q: (u[q][0] == c, know.cost(u[q])))}:
                        v = u[:q] + u[q + 1:]
                        if any(a == c for a, _ in v): X.append((p, K.fit(v, p[1]), sid, (i, c)))
        return X

    def score(keep):
        """每個組合：裝上去之後，全部評估點剩下要用的次數（別的隊沒這張卡的照舊，原本的銘文會被蓋掉）。"""
        out = {}
        for i, c in keep: o2 = {**own, c: i}; b = K.base(pts, o2); out[(i, c)] = (total - K.spend(pts, b) + .5 * (late_ins(c, i) - late_ins(c, own[c])) * (stage > 20), b)
        return out
    G = {}; keep = []
    try:
        j.step(1); cov = {p: K.cover(p, own) for p in pts}; X = variants(combos, cov); zb = [(p, t, sid) for p, D in cov.items() for t, sid in D]; n1 = 24 if len(X) < 4000 else 12
        with j.last(): y = K.rate(zb, n1, 61, 'pi', keep=False); o = {x: v for x, v in zip(zb, y)}; z = K.rate([x[:3] for x in X], n1, 61, 'pi', keep=False)      # 這一輪一定打完，太早按「不等了」也有東西可看
        bp = {p: max((o[(p, t, s)][0] + .02 * math.tanh(o[(p, t, s)][1] / 3) for t, s in D), default=0) for p, D in cov.items()}; wo = {}
        for p, D in cov.items():                            # 沒有這張卡的隊最好能到多少
            r = sorted(((o[(p, t, s)][0] + .02 * math.tanh(o[(p, t, s)][1] / 3), {c for c, _ in t}) for t, s in D), key=lambda x: -x[0])
            for c in own: wo[(p, c)] = next((v for v, u in r if c not in u), 0)
        m = collections.defaultdict(dict)
        for x, (a, g) in zip(X, z): m[x[3]][x[0]] = max(m[x[3]].get(x[0], 0), a + .02 * math.tanh(g / 3))
        rough = {k: sum(w * (use(bp[p]) - use(know.shrink(max(m[k].get(p, 0), wo[(p, k[1])]), bp[p], n1))) for p, w in pts.items()) + .5 * (late_ins(k[1], k[0]) - late_ins(k[1], own[k[1]])) * (stage > 20) for k in combos}
        o1 = sorted(rough, key=lambda k: -rough[k]); keep = list(dict.fromkeys(o1[:9] + [next(k for k in o1 if k[0] == i) for i in opts if any(k[0] == i for k in o1)])); G = {k: (rough[k], None) for k in o1}
        j.best = '目前領先：%s' % N.ci(o1[0][1], o1[0][0]) if o1 else ''
        for st, n, k in ((2, 90, 5), (3, 260, 0)):
            j.step(st); X = variants(keep, cov); K.rate(zb + [x[:3] for x in X], n, 60 + st, 'pi'); base = K.base(pts, own); total = K.spend(pts, base); g = score(keep); G.update(g); keep = sorted(keep, key=lambda x: -g[x][0]); j.best = '目前領先：%s' % N.ci(keep[0][1], keep[0][0])
            if k: keep = list(dict.fromkeys(keep[:k] + [next((x for x in keep if x[0] == i), None) for i in opts])); keep = [x for x in keep if x]
    except job.Halt:
        if not G: raise
    rows = []
    for i in opts:
        q = sorted((k for k in G if k[0] == i), key=lambda k: -(G[k][0] if G[k][1] else G[k][0] - 9 * bool(keep)))
        if not q: rows.append(dict(ins=i, to=None, gain=0, why='持有的卡都不能裝')); continue
        c = q[0][1]; v, b = G[q[0]]; up, dn = helped(pts, base, b) if b else ([], []); rows.append(dict(ins=i, to=c, old=own[c], gain=round(v, 3), up=up, down=dn, late=round(late_ins(c, i), 2), alt=[[k[1], round(G[k][0], 3)] for k in q[1:3]]))
    rows.sort(key=lambda r: -r['gain']); r = rows[0]
    if r['to']:
        e = '裝在%s' % N.c(r['to']) + ('（蓋掉%s）' % N.i(r['old']) if r['old'] else '') + '，接下來 %d 關平均少用 %.2f 次重置或刷新' % (horizon(stage), max(0, r['gain']))
        r['why'] = e + ('；最有幫助的是 ' + say_foes(r['up']) if r.get('up') else '；現在各隊勝率都很高，差別很小') + ('；後段也常這樣配' if r['late'] > .3 else '')
    return dict(rows=rows, avg=round(avg(K, pts, own), 4), span=[stage, stage + horizon(stage) - 1])


# ---------------------------------------------------------------- 選卡：8 選 2、5 選 1
CARD_STEPS = [('整理現有的好隊', 10), ('每張候選放進各敵陣的好隊試打', 30), ('對還不夠穩的敵陣，找兩張一起用的隊', 30), ('最後複驗', 10)]


def pick_cards(j, K, own, opts, stage, n):
    H = horizon(stage, True); pts = know.points(stage, H); kp = kappa(stage); j.step(0); ready(K, own, pts, 8, j); base = K.base(pts, own); sets = list(itertools.combinations(opts, n)); V = {}

    def score():
        b0 = K.base(pts, own); t0 = K.spend(pts, b0); one = {c: K.base(pts, own, new=(c,)) for c in opts}
        for q in sets:
            b = K.base(pts, own, new=q) if n > 1 else one[q[0]]; V[q] = (t0 - K.spend(pts, b), kp * sum(map(late, q)), b)
        return b0
    rank = lambda: sorted(V, key=lambda q: -(V[q][0] + V[q][1]))
    try:
        j.step(1); L = sorted((p for p in pts if base[p][0] < .985), key=lambda p: -pts[p] * use(base[p][0])); g = [L[i::4] for i in range(4) if L[i::4]]
        for r in range(0, max(1, len(L)), 12):              # 一次 12 個評估點，中途停也有東西可看
            if not L[r:r + 12]: break
            K.insert(own, L[r:r + 12], opts, 'pc'); score(); j.best = '目前領先：%s' % '、'.join(map(N.c, rank()[0]))
        score(); j.step(2); W = [p for p in L if K.best(p, own, new=opts)[0] < .97][:9]
        if W and not j.over():
            C, S = K.usage(own, pts); z = max(C.values(), default=1); C.update({c: .5 * z for c in opts}); t = max(3, 30 / math.ceil(len(W) / 3))
            with job.pool(3) as ex: list(ex.map(lambda a: K.grow(own, a[1], t, C, S, tag='pc%d' % (a[0] % 3), new=opts, maxnew=n), enumerate(W)))
        base = score(); j.step(3); X = []
        for q in rank()[:4]:
            for p in L: X += [(p, r[1], r[2]) for r in K.top(p, own, 2, new=q)]
        K.rate(list(dict.fromkeys(X)), 200, 55, 'pc')
    except job.Halt: pass
    base = score(); r = rank(); rows = []
    for q in r[:6]: up, _ = helped(pts, base, V[q][2]); rows.append(dict(cards=list(q), gain=round(V[q][0] + V[q][1], 3), near=round(V[q][0], 3), late=round(V[q][1], 3), up=up))
    solo = sorted(((round(K.spend(pts, base) - K.spend(pts, K.base(pts, own, new=(c,))), 3), round(late(c), 2), c) for c in opts), key=lambda x: -(x[0] + kp * x[1])); b = rows[0]
    b['why'] = '接下來 %d 關平均少用 %.2f 次重置或刷新' % (H, b['near']) + ('；最有幫助的是 ' + say_foes(b['up']) if b['up'] else '；眼前各隊勝率都很高，主要看後段') + '；後段常用程度：' + '、'.join('%s %.0f%%' % (N.c(c), 100 * late(c)) for c in b['cards'])
    return dict(rows=rows, solo=[dict(card=c, near=a, late=l) for a, l, c in solo], avg=round(avg(K, pts, own), 4), span=[stage, stage + H - 1])


# ---------------------------------------------------------------- 這關打誰
FOE_STEPS = [('手上的好隊逐一試打', 4), ('針對這一隊繼續找', 25), ('前幾名複驗', 6), ('看看為什麼這樣排', 4)]


def diff(t, prev):
    """和上一關的隊比，要動哪幾格：[[格, 'new'|'move'|'same', 上一關在第幾格]]。"""
    old = {c: i for i, (c, _) in enumerate(prev or ())}; return [[i + 1, 'new' if c not in old else 'same' if old[c] == i else 'move', old.get(c, -1) + 1] for i, (c, _) in enumerate(t)]


def moves(t, prev): return sum({'new': 1, 'move': .6, 'same': 0}[k] for _, k, _ in diff(t, prev)) + max(0, len(prev or ()) - len(t)) * .5


def lineup(j, K, own, stage, lid, prev=None, more=0, why=True):
    """more＝使用者按「再找久一點」時多找幾秒。prev＝上一關的隊（勝率差不多時挑改動少的）。"""
    p = (lid, stage)
    j.step(0)
    A = {}
    source = K
    if R.seen_slots(lid):
        # 已揭露的敵人只借用舊隊伍作起點，成績不進未知敵陣的隊庫。
        K = know.Know(transient=True)

    def show(r): j.best = '目前最好 %.1f%%：%s' % (100 * r[0], '、'.join(N.c(c) for c, _ in r[1])) if r and r[1] else ''
    try:
        with source.lock:
            points = sorted(source.T, key=lambda q: (q[0] != lid, abs(q[1] - stage)))
        for q in points:
            if q[0] == lid or abs(q[1] - stage) <= 30:
                for r in source.top(q, own, 12 if q[0] == lid else 2): A.setdefault((K.fit(r[1], stage), r[2]), 0)
        X = [(p, t, s) for t, s in list(A)[:90] if t]
        if X: z = K.rate(X, 40, 71, 'fo', keep=False); X = [x for x, _ in sorted(zip(X, z), key=lambda y: -(y[1][0] + .02 * math.tanh(y[1][1] / 3)))[:14]]; K.rate(X, 250, 72, 'fo')
        b = K.best(p, own); show(b); w = b[0]; secs = (more or (0 if w >= .99 else 6 if w >= .97 else 14 if w >= .93 else 25 if w >= .85 else 45)); j.step(1, max(1, secs))
        if secs:
            C, S = K.usage(own, know.points(stage, 20)); end = time.time() + secs
            while not j.over(end - 1) and K.best(p, own)[0] < .992:
                t = max(3, min(9, end - time.time()))
                with job.pool(3) as ex: list(ex.map(lambda k: K.grow(own, p, t, C, S, tag='fg%d' % k, seeds=[] if k == 2 else [x[1:] for x in X]), range(3)))
                show(K.best(p, own))
    except job.Halt: pass
    with j.last():
        j.step(2); T = K.top(p, own, 6)
        if not T:
            K.grow(own, p, 6, tag='fg'); T = K.top(p, own, 6)
        if not T:
            raise ValueError('找不到符合統率的隊伍，請檢查持牌')
        # 最後的顯示和排序只用同一輪的新樣本，避免混入初選或之前的複驗。
        seed = source.audit_seed(p)
        z = K.rate([(p, r[1], r[2]) for r in T], 700, seed, 'fo')
        T = sorted([(v[0], r[1], r[2], 700) for r, v in zip(T, z)], key=lambda r: -r[0])
        best = min((r for r in T if r[0] >= T[0][0] - .006), key=lambda r: moves(r[1], prev))
        show(best)
        note = ''
        if why and not j.want:
            j.step(3)
            try: note = reason(best[1], best[2], stage, lid)
            except (job.Halt, SystemExit): pass
    team = lambda r: dict(team=[list(x) for x in r[1]], sid=r[2], p=round(r[0], 4), n=r[3], cost=sum(map(know.cost, r[1])), diff=diff(r[1], prev))
    panel = dict(used=len(R.allocation(lid, R.seen_slots(lid), 700, seed)), total=len(R.enemy_versions(lid)))
    return dict(stage=stage, lid=lid, panel=panel, best=team(best), alt=[team(r) for r in T if r is not best][:3], why=note, cap=R.cap(stage), foe=R.enemy_level(stage), me=R.my_level(stage))


def reason(team, sid, stage, lid):
    """一句話的理由（why.ablate：拿掉哪張掉最多、哪個銘文最有用、兵法換掉差多少），繁體。"""
    import why
    T = stage; p, A, S, _ = why.ablate(list(team), sid, T, lid, 120, 'why')
    if p - min(a for a, _ in A.values()) < .06: T = stage + 30; p, A, S, _ = why.ablate(list(team), sid, T, lid, 120, 'why')
    x = sorted(A.items(), key=lambda z: z[1][0])[:3]; y = sorted(((c, p - b) for c, (a, b) in A.items() if b is not None), key=lambda z: -z[1])[:1]; ins = dict(team); k, v = max(S.items(), key=lambda z: z[1])
    s = ('' if T == stage else '這關太穩看不出差別，拿第 %d 關的難度比：' % T) + '原本 %.0f%%，' % (100 * p) + '、'.join('少了%s剩 %.0f%%' % (N.c(c), 100 * a) for c, (a, _) in x)
    if y and y[0][1] >= .04: s += '；%s的%s值 %.0f%%' % (N.c(y[0][0]), N.i(ins[y[0][0]]), 100 * y[0][1])
    return s + ('；兵法不用%s、改%s剩 %.0f%%' % (N.SID[sid], N.SID[k], 100 * v) if p - v >= .03 else '；兵法用%s或%s差不多' % (N.SID[sid], N.SID[k]))


# ---------------------------------------------------------------- 後續規劃
def gains(a, b):
    """第 a 關打完到第 b 關開打前，還會選幾次卡、幾次銘文：(張數, 銘文數)。"""
    c = i = 0
    for s in range(a + 1, b + 1):
        if (s - 1) % 5 == 0: c += 2 if s <= 100 else 1
        else: i += 1
    return c, i


GIFT = (20, 40, 60, 80, 100, 150, 200, 250, 300, 350, 400)  # docs/dungeon-rewards-20261216.md


def forecast(probabilities, resets, refreshes):
    """最大化通過整段的機會。戰前可刷新，敗後先重置，同一組可重試或再刷新。"""
    if not probabilities:
        return None, None
    future = [[1.] * (refreshes + 1) for _ in range(resets + 1)]
    for step in range(len(probabilities) - 1, -1, -1):
        ps = probabilities[step]
        # same[f][i] 是重置後再次面對對手 i、手上還有 f 次刷新時的最佳通關機會。
        same = [[0.] * len(ps) for _ in range(refreshes + 1)]
        if step == 0:
            next_floor = [row[-1] for row in future]
        for r in range(resets + 1):
            for f in range(refreshes + 1):
                redraw = future[r][f - 1] if f else 0.
                won = future[r][f]
                same[f] = [max(redraw, p * won + (1 - p) * retry)
                           for p, retry in zip(ps, same[f])]
                future[r][f] = sum(same[f]) / len(ps)
    refresh = [row[-2] for row in future] if refreshes else None
    return future[resets][refreshes], dict(win=next_floor, refresh=refresh)


def reach(probabilities, resets, refreshes):
    return forecast(probabilities, resets, refreshes)[0]


def advise(route, p):
    """已看到本關敵陣，將直接打與消耗一次刷新放在相同目標下比較。"""
    if not route or not route['decision'] or not route['decision']['refresh']:
        return None
    policy = route['decision']
    retry = 0.
    for won, redraw in zip(policy['win'], policy['refresh']):
        fight = p * won + (1 - p) * retry
        retry = max(fight, redraw)
    return dict(fight=fight, refresh=redraw, goal=policy['goal'],
                do='refresh' if redraw > fight else 'fight')


def route(K, own, stage, left=None, far=60):
    """只有整關都查得到的連續區間才可推估。未知敵人不以已知平均代替。"""
    out, curve, cache, probabilities = [], [], {}, []
    gap = None

    def val(l, T):
        if (l, T) not in cache: r = K.best((l, T), own, covered=True); cache[(l, T)] = r[0] if r[1] else None
        return cache[(l, T)]

    def at(l, x):
        """第 x 關對敵陣 l 的勝率：兩個代表關數之間用 logit 內插。"""
        A = know.SEC[know.section(x)][2]; hi = know.anchor(x); lo = max((a for a in A if a <= x), default=hi); a, b = val(l, lo), val(l, hi)
        if hi < x: return None
        if a is None or b is None or lo >= hi: return b
        g = lambda p: math.log(max(.004, min(.996, p)) / (1 - max(.004, min(.996, p)))); return min(max(a, b), max(min(a, b), 1 / (1 + math.exp(-(g(a) + (g(b) - g(a)) * (x - lo) / (hi - lo))))))
    for x in range(stage, min(stage + far, know.SEC[-1][1] + 2)):
        ids = R.level_ids(x)
        v = [at(l, x) for l in ids]
        missing = [lid for lid, p in zip(ids, v) if p is None]
        if missing:
            gap = dict(stage=x, missing=missing, known=len(ids) - len(missing), total=len(ids))
            break
        curve.append([x, round(sum(v) / len(v), 4), round(min(v), 4)])
        probabilities.append(v)
    for k in range(know.section(stage), len(know.SEC)):
        a, b, T = know.SEC[k]; lo = max(stage, a + 1 if a > 1 else 1)
        if lo >= stage + far: break
        rows = []
        for l in R.level_ids(lo):
            first = at(l, lo)
            if first is None:
                continue
            ts = [lo] + [t for t in T if lo < t < stage + far]
            samples = [(t, at(l, t)) for t in ts]
            values = [[t, round(w, 3)] for t, w in samples if w is not None]
            rows.append(dict(lid=l, name=R.ROG[l].get('name'), at=values, p=min(w for t,w in values)))
        n = len(R.level_ids(lo))
        avg = round(sum(r['at'][0][1] for r in rows) / len(rows), 3) if rows else None
        out.append(dict(a=lo, b=b + 1, n=n, known=len(rows), avg=avg, more=gains(stage, lo),
                        rows=sorted(rows, key=lambda r: r['p'])))
    chance, decision, gift = None, None, []
    if probabilities and left:
        budget = left['reset'], left['refresh']
        chance, decision = forecast(probabilities, *budget)
        decision['goal'] = curve[-1][0]
        for x in GIFT:
            if stage <= x <= curve[-1][0]:
                prob, choice = forecast(probabilities[:x - stage + 1], *budget)
                if not gift:
                    decision = dict(choice, goal=x)
                gift.append([x, prob])
    signature = tuple(sorted(own.items()))
    wish = {k: v for k, v in list(K.wish.items()) if v.get('roster') == signature
            and stage <= int(k.split(',')[1]) < stage + far}
    return dict(stage=stage, curve=curve, sections=out, gap=gap, chance=chance,
                upto=curve[-1][0] if curve else None, wish=wish, gift=gift, decision=decision)
