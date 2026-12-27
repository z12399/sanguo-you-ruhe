"""全局計畫（2026-12-26）：所有敵陣一起看，每張卡最後該裝哪個銘文、該拿哪些新卡，讓第 END2 關前用掉的重置＋刷新最少。
一張卡只能裝一個銘文，不能每組敵陣各算各的（target.py）：左慈在田豐隊要「城主」、在別隊要「紅瞳!」。
做法：從現在的配置出發，輪流挑最花次數的敵陣，讓它自由換卡、換銘文（target.Dream），找到的好隊當成「一包改動」，拿去全部敵陣重算，
總次數真的變少才收進計畫；中間穿插掃一次單一銘文的改動，並把沒用的改動退回。
結果寫 WORK/plan.json：a＝每張卡的最終銘文，need＝還缺的每一樣「少了它會多用幾次」，goals.py 用它替挑卡、挑銘文加分。
用法：SG_CORES=big SG_BG=1 python plan.py <總秒數> [每段秒數，預設 40]"""
import bisect, collections, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, draft, fast, target, libd, climb

TP, TPS, END2 = 390, (360, 420), 450                             # 搜尋時看第 TP 關；收不收看 TPS 兩關（有的隊會在某一關突然斷崖，只看一關會被騙）；算到第幾關為止。2026-12-26 21:45：期望終點估到第 404 關，由 318、(314, 336)、365 後移到 355、(330, 380)、410；12-27 08:00：估到第 442 關，再後移
LI, LC = .02, .05                                          # 每多缺一個銘文、一張新卡算多少代價（次），免得收進沒用的改動
CK = (.05, .19, .42, .67, .88, 1.05, 1.2, 1.3)                   # 同一種銘文缺第 1、2、3… 份各多算多少代價：每關只有 4.1% 出現某一種，第 3 份平均要到第 330 多關才拿得到。＝平均還沒拿到的機率 × 一份約值 1.4 次


def lack(want):
    """want＝還缺的銘文清單（可重複）→ 代價。"""
    return sum(LI + CK[min(k, len(CK) - 1)] for v in collections.Counter(want).values() for k in range(v))


_U = [(draft.use(i / 2000), i / 2000) for i in range(2001)][::-1]                 # 次數由小到大，反查勝率用


def eff(ps):
    """幾個關數的勝率合成一個：先各自換算成要用掉幾次再平均，再反查回勝率。前一關八成、後一關 0% 的隊（賀齊隊）平均只用 0.7 次，直接平均勝率會算成 1.2 次。"""
    u = sum(map(draft.use, ps)) / len(ps); return ps[0] if len(set(ps)) == 1 else round(_U[min(len(_U) - 1, bisect.bisect_left(_U, (u, -1)))][1], 4)

F = R.WORK / os.environ.get('PLAN_FILE', 'plan.json')              # 想從別的起點再規劃一份來比，就設 PLAN_FILE=plan-b.json
Q1, Q2, Q3 = (24, 200), 2000, 900                           # 初篩每隊打幾場（全部隊、前幾名再補）；複驗每組打幾場；算缺件價值時每組打幾場


def shrink(new, old, n):
    """差距小於誤差的就往 0 收：幾十組敵陣的雜訊加起來會比真正的進步還大（每組打 400 場時總次數的誤差約 ±0.3 次）。"""
    d = new - old; v = max(.02, old * (1 - old)) * 1.3 / n; return old + d * d * d / (d * d + v) if d else old


H = 1000                                                    # 編號＋1000＝同一組敵陣的「備案」：只准用現在就有的卡（一直沒看到想要的新卡時就靠它）


def name(l): return '%s%d%s' % (R.ROG[l % H].get('name'), l % H, '備案' if l >= H else '')


def unseen(st, pool):
    """想要的某張新卡，打到第 301 關以後要用時還沒出現過的平均機率：每 5 關從沒拿過的卡裡抽 5 張（2026-12-26 18:10）。"""
    S = range(max(301, st + 1), max(END2, st + 2)); return sum((1 - 5 / max(6, pool)) ** ((x - 1) // 5 - (st - 1) // 5) for x in S) / len(S)


def weights(st):
    """之後會遇到幾次，按難度打折：第 280 關算 0，之後照平方往上加，第 TP 關算 1（第 450 關約 2.4）。照 reach.py 量到的失敗率（計畫湊齊時第 318 關 2%、352 關 6%、395 關 9%、420 關 17%）定的，大約和（關數－280）的平方成正比；敵方等級變陡時跟著變。"""
    w = collections.defaultdict(float)
    for x in range(st, 999):
        v = R.virtual(x)
        if v > END2: break
        ids = [l for l in R.level_ids(x) if 300 <= l < draft.TOP]
        for l in ids: w[l] += (max(0, v - 280) / (TP - 280)) ** 2 / len(R.level_ids(x))
    return {l: x for l, x in w.items() if x > .05}


class Plan:
    def __init__(s, own, new, st, tag='pl'):
        s.now, s.new, s.tag = dict(own), list(new), tag; s.a = {**s.now, **{c: '' for c in new}}; s.st = st; s.sh = collections.defaultdict(dict); s.C, s.E = {}, {}; s.cap = R.cap(TP); s.p = {}; s.log = []; s.split()

    def split(s):
        """每組敵陣拆成兩份：想要的新卡拿到了（l）、一直沒看到（l＋H，只能用現在有的卡）。"""
        s.q = unseen(s.st, len(s.new)); w = weights(s.st); s.wt = {**{l: v * (1 - s.q) for l, v in w.items()}, **{l + H: v * s.q for l, v in w.items()}}

    def own(s, t): return all(n in s.now for n in t)

    def full(s, l): return s.wt.get(l % H, 0) + s.wt.get(l % H + H, 0)

    def enc(s, n, i):
        k = (n, i)
        if k not in s.E: s.E[k] = R.deck([k])[0]
        return s.E[k]

    def win(s, items, q, sd=0):
        """items＝[(敵陣, 卡名順序, 兵法, 配置)] → 勝率。同一隊（含銘文）同樣場數只打一次；超過統率就少帶最後一張。"""
        K = []
        for l, t, sid, a in items:
            d = tuple(s.enc(n, a.get(n, '')) for n in t)
            while R.cost(d) > s.cap: d = d[:-1]
            K.append((d, sid, l % H, q, sd))
        U = [k for k in dict.fromkeys(K) if k not in s.C]
        z = R.run([(d, sid, 0, T, l) for T in TPS for d, sid, l, _, _ in U], max(8, q // len(TPS)), seed0=7000 + q + sd, tag=s.tag) if U else []
        for i, k in enumerate(U): s.C[k] = eff([z[i + j * len(U)]['win'] / z[i + j * len(U)]['n'] for j in range(len(TPS))])
        return [s.C[k] for k in K]

    def add(s, l, t, sid):
        for k in ((l % H, l % H + H) if s.own(t) else (l % H,)): s.sh[k].setdefault((tuple(t), sid), 0.)

    def rate(s, a, ls=None, touched=None, q=Q1, keep=3, sd=0):
        """這個配置下每組敵陣的最好勝率 {敵陣: (勝率, 隊, 兵法)}。touched＝改過的卡：沒用到這些卡的隊沿用原本數字。"""
        return s.rates([(a, ls, touched)], q, keep, sd)[0]

    def rates(s, V, q=Q1, keep=3, sd=0):
        """V＝[(配置, 敵陣或 None, 改過的卡或 None)]，好幾個配置一次送上手機打（一個一個送，光等手機開工就要兩倍時間）。"""
        V = [(a, list(ls or s.wt), tc) for a, ls, tc in V]; I = [(k, l, t, sid) for k, (a, ls, tc) in enumerate(V) for l in ls for (t, sid) in s.sh[l] if tc is None or tc & set(t)]; by = collections.defaultdict(list)
        for (k, l, t, sid), p in zip(I, s.win([(l, t, sid, V[k][0]) for k, l, t, sid in I], q[0], sd)): by[(k, l)].append((p, t, sid))
        J = [(k, l, t, sid) for (k, l), v in by.items() for p, t, sid in sorted(v, key=lambda x: -x[0])[:keep]]; out = [{} for _ in V]
        for (k, l, t, sid), p in zip(J, s.win([(l, t, sid, V[k][0]) for k, l, t, sid in J], q[1], sd)):
            if p > out[k].get(l, (-1,))[0]: out[k][l] = (p, t, sid)
        # 有隊用到改動的卡的敵陣，再和不含改動卡的前兩隊比；完全沒用到的敵陣不受影響
        X = [(k, l, x) for k, (a, ls, tc) in enumerate(V) if tc is not None for l in ls if l in out[k] for x in [x for x in s.p.get(l, []) if not tc & set(x[1])][:2]]
        for (k, l, x), p in zip(X, s.win([(l, x[1], x[2], V[k][0]) for k, l, x in X], q[1], sd)):
            if p > out[k].get(l, (-1,))[0]: out[k][l] = (p, *x[1:])
        return out

    def refresh(s, q=(24, 400), keep=5):
        """重算目前配置下每組敵陣的前幾名。"""
        I = [(l, t, sid, s.a) for l in s.wt for (t, sid) in s.sh[l]]; by = collections.defaultdict(list)
        for (l, t, sid, _), p in zip(I, s.win(I, q[0])): by[l].append((p, t, sid))
        J = [(l, t, sid, s.a) for l in by for p, t, sid in sorted(by[l], key=lambda x: -x[0])[:keep]]; s.p = collections.defaultdict(list)
        for (l, t, sid, _), p in zip(J, s.win(J, q[1])): s.p[l].append((p, t, sid))
        for l in s.p: s.p[l].sort(key=lambda x: -x[0])
        for l in s.sh:                                      # 隊太多就留好的
            if len(s.sh[l]) > 26: g = {x[1:]: 1 for x in sorted(by[l], key=lambda x: -x[0])[:18]}; s.sh[l] = {k: 0. for k in s.sh[l] if k in g}

    def damp(s, r, o, n):
        """把 r 裡和現在 o 的差距按誤差收斂。"""
        return {l: (shrink(x[0], o[l][0], n), *x[1:]) if l in o and x is not o[l] else x for l, x in r.items()}

    def J(s, r, a):
        """總次數＋缺件代價。r＝{敵陣: (勝率, …)}。"""
        used = {n for x in r.values() for n in x[1]}; return sum(s.wt[l] * draft.use(r[l][0] if l in r else 0) for l in s.wt) + lack(a[n] for n in a if a[n] != s.now.get(n, '')) + LC * len(used - set(s.now))

    def cur(s, q=None):
        """目前配置下每組敵陣最好的一隊；給 q 就用和初篩同樣場數、同樣種子的勝率，成對比較才公平。"""
        L = [l for l in s.wt if s.p.get(l)]
        if not q: return {l: s.p[l][0] for l in L}
        X = [(l, x) for l in L for x in s.p[l][:3]]; out = {}
        for (l, x), p in zip(X, s.win([(l, x[1], x[2], s.a) for l, x in X], q)):
            if p > out.get(l, (-1,))[0]: out[l] = (p, *x[1:])
        return out

    def trial(s, ch, extra=()):
        """把 ch＝{卡: 銘文} 收進配置會怎樣（extra＝這包改動帶來的新隊 [(敵陣, 隊, 兵法)]）。回傳 (省幾次, 新配置, 結果)。"""
        extra = [(k, t, sid) for l, t, sid in extra for k in ((l % H, l % H + H) if s.own(t) else (l % H,))]
        for l, t, sid in extra: s.add(l, t, sid)
        a = {**s.a, **ch}; tch = {n for n in ch if s.a.get(n, '') != ch[n]} | {n for _, t, _ in extra for n in t if n not in s.now}; o = s.cur(Q1[1]); r = {**o, **s.rate(a, touched=tch or {'-'})}
        for l, t, sid in extra:                             # 只靠現有銘文就更好的隊也算
            p = s.win([(l, t, sid, a)], Q1[1])[0]
            if p > r.get(l, (-1,))[0]: r[l] = (p, t, sid)
        return s.J(o, s.a) - s.J(s.damp(r, o, Q1[1]), a), a, r

    def confirm(s, a, r, n=Q2, sd=9):
        """換一組種子、場數加多複驗：只比有變的敵陣，兩邊各拿剛才選出的那一隊、用同樣的種子打。回傳 (省幾次, {敵陣: (原本, 改後)})。"""
        o = s.cur(); L = [l for l in r if l not in o or r[l][1:] != o[l][1:] or any(s.a.get(n, '') != a.get(n, '') for n in r[l][1])]; A = s.win([(l, r[l][1], r[l][2], a) for l in L], n, sd); L2 = [l for l in L if l in o]; O = dict(zip(L2, s.win([(l, o[l][1], o[l][2], s.a) for l in L2], n, sd)))
        return sum(s.wt[l] * (draft.use(O.get(l, 0)) - draft.use(shrink(p, O.get(l, 0), n))) for l, p in zip(L, A)) - (s.J({}, a) - s.J({}, s.a)), {l: (O.get(l, 0), p) for l, p in zip(L, A)}

    def found(s):
        """選卡評估（pickone.py plan=True）順便找到的隊也拿來用。"""
        try: L = [x for x in open(R.WORK / 'pickteams.jsonl', encoding='utf-8') if x.endswith('\n')]
        except OSError: return 0
        k = 0
        for x in L[getattr(s, 'pt', 0):]:
            l, v = json.loads(x)
            for t, sid in v:
                if l in s.wt and all(n in s.a for n in t) and (tuple(t), sid) not in s.sh[l]: s.add(l, t, sid); k += 1
        s.pt = len(L); return k

    def sync(s):
        """推關程式又拿到新卡、新銘文：更新現況。計畫本來就沒打算動的卡，跟著改成現在的銘文（除非明顯比較差，那就把原本的記成還缺）。"""
        R.reload_levels(); d, own, st = mine(); s.st = st; s.split(); ch = {n: i for n, i in own if s.now.get(n) != i}
        if not ch: return False
        old, s.now = s.now, dict(own)
        for n, i in ch.items():
            if s.a.get(n, '') == old.get(n, '') and s.a.get(n, '') != i and (not old.get(n) or s.trial({n: i})[0] > -.02): s.a[n] = i
        s.new = draft.pool(set(s.now)); s.split()
        for l in [l for l in s.sh if l < H]:                # 剛拿到的新卡：用到它的隊現在也能當備案
            for t, sid in list(s.sh[l]): s.add(l, t, sid)
        s.refresh(); return True

    def export(s):
        """計畫的好隊裡，銘文現在就都裝好的，存進規劃隊庫，推關找陣容和挑選時才用得到。"""
        T = collections.defaultdict(list); X = s.__dict__.setdefault('sent', set())
        for l in s.p:
            for p, t, sid in s.p[l][:6]:
                if (l % H, t, sid) not in X and all(n in s.now and s.a[n] == s.now[n] for n in t): X.add((l % H, t, sid)); T[l % H].append([[[n, s.now[n]] for n in t], sid, round(p, 3)])
        if T: draft.save(T, {l: TP for l in T})

    def take(s, a, note): s.a = a; s.refresh(); s.deps(); s.log.append(note); s.save()

    def need(s):
        """還缺的每一樣：少了它會多用幾次、影響哪幾組敵陣。先找少了它時最好的替代隊，再兩邊各打 Q3 場比。"""
        o = s.cur(); used = {n for x in o.values() for n in x[1]}; out = []; T = []
        M = [(n, {**s.a, n: s.now.get(n, '')}) for n in s.a if s.a[n] != s.now.get(n, '')]; T = [('銘', s.a[n], n, a, r) for (n, a), r in zip(M, s.rates([(a, [l for l in o if n in o[l][1]], {n}) for n, a in M]))]
        for n in s.a:
            if n not in s.now and n in used: T.append(('卡', n, '', s.a, {l: max([x for x in s.p[l] if n not in x[1]] + s.p.get(l + H, [])[:1], default=(0, (), 0), key=lambda x: x[0]) for l in o if n in o[l][1]}))
        I = [(l, x[1], x[2], a) for _, _, _, a, r in T for l, x in r.items() if x[1]] + [(l, o[l][1], o[l][2], s.a) for l in o]; s.win(I, Q3, 5)
        for k, op, n, a, r in T:
            v = {}
            for l, x in r.items():
                p0 = s.win([(l, o[l][1], o[l][2], s.a)], Q3, 5)[0]; p = s.win([(l, x[1], x[2], a)], Q3, 5)[0] if x[1] else 0.; g = (s.full(l) if k == '卡' else s.wt[l]) * (draft.use(shrink(p, p0, Q3)) - draft.use(p0))      # 新卡一拿到，備案那份也跟著省
                if g > .004: v[l % H] = round(v.get(l % H, 0) + g, 3)
            out.append((k, op, n, round(sum(v.values()), 3), v))
        return sorted(out, key=lambda x: -x[3])

    def deps(s, q=200):
        """每張卡在計畫裡的銘文，對哪些敵陣有多重要：{卡: {敵陣: 拿掉它會多用幾次}}。只比三種：現在最好的一隊、同一隊但這張卡沒銘文、前幾名裡不含這張卡的隊。計畫沒變就用上次算的。"""
        o = s.cur(); key = (tuple(sorted(s.a.items())), tuple(sorted((l, x[1:]) for l, x in o.items())))
        if s.__dict__.get('dk') != key:
            o = s.cur(q); K = [(n, l) for l in o for n in o[l][1] if s.a.get(n)]; z = dict(zip(K, s.win([(l, o[l][1], o[l][2], {**s.a, n: ''}) for n, l in K], q))); s.dep = {}
            for n, l in K:
                p = max([z[(n, l)]] + [x[0] for x in s.p[l] if n not in x[1]]); v = round(s.wt[l] * (draft.use(shrink(p, o[l][0], q)) - draft.use(o[l][0])), 3)
                if v > .02: s.dep.setdefault(n, {})[l] = v
            s.dk = key
        return s.dep

    def price(s, n, i, l0, q=(8, 80)):
        """卡 n 改裝銘文 i，除了 l0 以外的敵陣一共會多用幾次：拿計畫裡各組的隊真的打一遍。deps 算的是「整個拿掉」，常常高估一倍（2026-12-26：卑彌呼的假死5 拿掉要 3.5 次，改裝幻化! 只要 1.45 次）。"""
        k = (n, i); P = s.__dict__.setdefault('px', {})
        if P.get('dk') != s.dk: P.clear(); P['dk'] = s.dk
        if k not in P: o = s.cur(q[1]); r = s.rate({**s.a, n: i}, touched={n}, q=q); P[k] = {l: s.wt[l] * (draft.use(shrink(r[l][0], o[l][0], q[1])) - draft.use(o[l][0])) for l in r if l in o}
        return max(0., sum(v for l, v in P[k].items() if l % H != l0 % H)) + LI

    def rare(s, n, i):
        """卡 n 改要銘文 i 會多等多久的代價：已經裝著就不用等；同一種已經有別張卡在等，就排在後面。原本在等的那個不用等了，退回來。"""
        o = s.now.get(n, ''); k = [sum(a == j != s.now.get(m, '') for m, a in s.a.items() if m != n) for j in (i, s.a[n])]; f = lambda j, c: 0 if j == o else CK[min(c, len(CK) - 1)]; return f(i, k[0]) - f(s.a[n], k[1])

    def freed(s):
        """freeclimb.py 已經找到五成以上解法的敵陣：就算現在 0%，也有好起點可以爬。"""
        try: return {x[0] for x in map(json.loads, open(R.WORK / 'free.jsonl', encoding='utf-8')) if x[1] >= .5}
        except OSError: return set()

    def lock(s, l, part=.5):
        """替敵陣 l 找新隊時不准動銘文的卡：別的敵陣靠它的程度，超過這一組最多能省的一半。"""
        g = s.wt[l] * max(0, draft.use(s.p[l][0][0]) - draft.use(.95)) if s.p.get(l) else 9; return {n for n, v in s.dep.items() if sum(x for k, x in v.items() if k % H != l % H) > part * g}

    @staticmethod
    def merge(v):
        """備案那份併回同一組敵陣。"""
        o = {}
        for l, x in v.items(): o[l % H] = round(o.get(l % H, 0) + x, 3)
        return o

    def keeps(s): return {n: [s.now[n], round(sum(v.values()), 3), s.merge(v)] for n, v in s.deps().items() if s.now.get(n) and s.a[n] == s.now[n]}      # 已經裝對的銘文各值幾次；挑銘文時用來避免蓋掉

    def save(s, need=None, keep=None):
        d = json.load(open(F, encoding='utf-8')) if F.exists() else {}
        d.update(t=time.time(), when=time.strftime('%m-%d %H:%M'), a={n: i for n, i in s.a.items() if i != s.now.get(n, '')}, J=round(s.J(s.cur(), s.a), 2), J0=round(s.J0, 2), p={l: [round(x[0], 3), list(x[1]), x[2]] for l, x in s.cur().items() if l < H}, q=round(s.q, 3), **{k: {l: [[round(x[0], 3), list(x[1]), x[2]] for x in v[:5]] for l, v in s.p.items() if (l >= H) == (k == 'toph')} for k in ('top', 'toph')}, sh={l: [[list(t), sid] for t, sid in {**v, **s.sh.get(l + H, {})}] for l, v in s.sh.items() if l < H}, log=s.log[-60:], done=getattr(s, 'done', 0))
        if need is not None: d['need'] = need
        if keep is not None: d['keep'] = keep
        if s.__dict__.get('dep') is not None: d['dep'] = {n: s.merge(v) for n, v in s.dep.items()}
        d['sharp'] = s.__dict__.get('sharp') or d.get('sharp', 0)      # 別的程式存檔時不要把它歸零，不然 plan.py 每次重開都要重掃一遍「#」銘文
        s.export(); q = F.with_suffix('.tmp'); q.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8'); q.replace(F); s.mt = F.stat().st_mtime

    def reload(s):
        """別的程式（assign.py）改寫了 plan.json 就接手它的配置和隊伍。"""
        if not getattr(s, 'mt', 0) or F.stat().st_mtime == s.mt: return False
        d = json.load(open(F, encoding='utf-8')); s.mt = F.stat().st_mtime; s.a = {n: d['a'].get(n, s.now.get(n, '')) for n in s.a}
        for l, v in d['sh'].items():
            for t, sid in v:
                if all(n in s.a for n in t): s.add(int(l), t, sid)
        s.refresh(); s.deps(); return True


def idle(): climb.idle()


def seen0(k):
    """每組敵陣搜過幾次。存檔接續，免得每次重開都又從最難的幾組搜起；重開時打八折，情況變了還是會再試。"""
    try: return collections.Counter({int(l): .8 * n for l, n in json.load(open(R.WORK / ('seen-%s.json' % k), encoding='utf-8')).items()})
    except Exception: return collections.Counter()


def seen1(k, c): (R.WORK / ('seen-%s.json' % k)).write_text(json.dumps(c), encoding='utf-8')


def mine():
    """(紀錄, 現在的牌, 第幾關前)。暫停時已經算好要拿的卡（presel.json）也當成拿到了。"""
    d = B.load(); own = [tuple(x) for x in d['owned']]; st = libd.stage_now(d); have = dict(own)
    try: q = json.load(open(R.WORK / 'presel.json', encoding='utf-8'))
    except Exception: q = {}
    return d, own + [(c, '') for c in q.get('w', []) if q.get('stage') == st and c not in have], st


def search(s, l, secs, lw, maxneed=6, lock=(), free=2):
    """以目前計畫為底，讓敵陣 l 自由換卡換銘文；lock 裡的卡不准換銘文（別的敵陣很靠它），只有第 free 路不受限。回傳 [(勝率, 隊, 兵法, {卡: 銘文})]。"""
    used = {n for x in s.cur().values() for n in x[1]}; own = l >= H; base = [(n, s.a[n]) for n in s.a if n in s.now or n in used and not own]; new = [n for n in s.a if n not in s.now and n not in used and not own]; pos = {n: i for i, n in enumerate([x[0] for x in base] + new)}
    seeds = [(tuple(pos[n] for n in t), sid, 0) for t, sid in s.sh[l]]; alt = [(tuple(pos[n] for n in x[1]), x[2], 0) for q in s.p if q != l for x in s.p[q][:1] if all(n in pos for n in x[1])]; ban = s.p[l][0][2] if s.p.get(l) else None

    def one(k):
        o = target.Dream(base, new, TP, [l % H], lw, tag='%s%d' % (s.tag, k), mix=(.3, .5, .4)[k]); o.maxneed = maxneed; o.rng.seed(time.time_ns() + k)
        if k != free:
            for q in range(o.nb):
                if o.owned[q][0] in lock: o.vars[q], o.vw[q] = [], []
        if k == 2 and ban: fast.other(o, ban)
        S = (seeds, alt + seeds[:3], alt + seeds)[k]; return o, o.search(seeds=[c for c in dict.fromkeys(S) if o.ok(c[0]) and c[1] in o.sids], wide=100, secs=secs, final=300)
    with ThreadPoolExecutor(3) as ex: V = list(ex.map(one, range(3)))
    out = []
    for o, r in V:
        for p, c in r[:2]:
            p2, c2, _ = target.prune(o, c, TP, n=400); out.append((p2, tuple(o.owned[i][0] for i in c2[0]), c2[1], {o.owned[i][0]: o.owned[i][1] for i in c2[0] if o.owned[i][1] != s.a[o.owned[i][0]]}))
    return sorted(out, key=lambda x: -x[0])


def soft(s, l, k=0, say=None, starts=None, lams=(1.,)):
    """替敵陣 l 用「單步改動全試」往上爬（polish.near：換位置、插隊、換卡、換兵法、任何卡換任何會出現的銘文）。動到別的敵陣很靠的銘文要扣分：
    扣多少＝那個銘文拿掉後其他敵陣會多用幾次（deps），所以找到的是和整個計畫相容的解法，而不是只顧這一組。
    第 k 次的起點輪流用：計畫裡這組最好的隊、freeclimb.py 放開找到的好隊（帶它自己的銘文）。starts＝自己指定起點 [((卡, 銘文), …), 兵法]，取第 k 好的。
    lams＝扣分的倍率，由小到大一段一段加重（2026-12-26 19:50）：放開找到的 98% 隊一開始就全額扣分的話，前幾步只顧著把銘文換掉，會直接掉到 0% 爬不回來。每段的結果都回傳。回傳 [(勝率, 隊, 兵法, {卡: 銘文})]。"""
    import itertools, polish
    dep = s.deps(); w = s.wt[l] if l >= H else s.full(l); alt = s.p[l + H][0][0] if l < H and s.p.get(l + H) else 0; e0 = l % H; hold = s.__dict__.get('hold', ()); ops = {n: [] if n in hold else [op for op in dict.fromkeys(target.OPS + [s.a[n], s.now.get(n, '')]) if not op or R.IID[op] not in B.C[R.CID[n]]] for n in s.a};      # hold＝不准動銘文的卡（perturb.py 剛硬收的）
    hurt = {n: sum(x for q, x in v.items() if q % H != l % H) for n, v in dep.items()}; pool = {n: i for n, i in s.a.items() if l < H or n in s.now}; used = {n for x in s.cur().values() for n in x[1]}; sd = int(time.time()) % 90000
    ex = {}; rare = {}; pen = lambda t: sum((ex.get((n, i), .6 * hurt.get(n, 0) + LI) + (rare[(n, i)] if (n, i) in rare else rare.setdefault((n, i), s.rare(n, i))) if i != s.a[n] else 0) + (LC if n not in s.now and n not in used else 0) for n, i in t); isnew = lambda t: l < H and any(n not in s.now for n, _ in t); val = lambda p, t: -w * ((1 - s.q) * draft.use(p) + s.q * draft.use(alt if isnew(t) else max(alt, p)) if l < H else draft.use(p)) - pen(t); cost = lambda t: sum(R.cost([polish.enc(y)]) for y in t)
    S = starts or [(tuple((n, s.a[n]) for n in x[1]), x[2]) for x in s.p[l][:3]]
    try: S += [] if starts else [(tuple((n, i) for n, i in x[2]), x[3]) for x in map(json.loads, open(R.WORK / 'free.jsonl', encoding='utf-8')) if x[0] == e0 and all(n in pool for n, _ in x[2])]
    except OSError: pass
    S = [x for x in dict.fromkeys(S) if cost(x[0]) <= s.cap]; z = polish.rate(S, e0, 300, sd); o = sorted(zip(S, z), key=lambda y: -val(y[1][0], y[0][0])); mine = [y for y in o if all(i == s.a[n] for n, i in y[0][0])]; free = [y for y in o if y not in mine]; use = free if free and (k % 2 or not mine or mine[0][1][0] < .1) else mine; (t, sid), (p0, _) = o[min(k, len(o) - 1)] if starts else use[(k // 2) % min(len(use), 4)]; step = 0;      # 計畫的隊和放開找到的隊輪流當起點；計畫的隊不到一成就直接從放開的開始
    base = val(s.p[l][0][0], [(n, s.a[n]) for n in s.p[l][0][1]]); ex.update({(n, i): s.price(n, i, l) for n, i in t if i != s.a[n] and hurt.get(n, 0) > .1})
    out = []
    for lam in lams:
      stop = step + 14; vl = lambda p, t: val(p, t) + (1 - lam) * pen(t)
      while (p0 < .985 or pen(t) > .05) and step < stop:        # 勝率夠了也要繼續把搶到別組的銘文換掉（2026-12-26 18:35 以前到 98.5% 就停，張寧隊的 99% 解法永遠帶著 9.5 次的代價）
          idle(); g = w * max(.6, (draft.use(p0) - draft.use(min(.985, p0 + .12))) / .12); e = lambda y, z, c: z[0] + c * z[1] - lam * pen(y[0]) / g; N = {q: v for q, v in polish.near(t, sid, pool, ops).items() if cost(q[0]) <= s.cap}; X = list(N); sd += 7
          X = [x for x, _ in sorted(zip(X, polish.rate(X, e0, 12, sd)), key=lambda y: -e(y[0], y[1], .02))[:100]]; o = sorted(zip(X, polish.rate(X, e0, 120, sd + 1)), key=lambda y: -e(y[0], y[1], .005))
          new = list(dict.fromkeys((n, i) for x, _ in o[:14] for n, i in x[0] if i != s.a[n] and hurt.get(n, 0) > .1 and (n, i) not in ex))[:4]      # 前幾名要搶的銘文，代價真的打一遍算準
          if new: ex.update({k: s.price(*k, l) for k in new}); o.sort(key=lambda y: -e(y[0], y[1], .005))
          X = [x for x, _ in o[:14]]
          for a, b in itertools.combinations([x for x, _ in o[:12]], 2):
              (i, u), (j, v) = N[a], N[b]
              if i is None or j is None or i == j or (i != 's' and j != 's' and u[0] == v[0]): continue
              y, q = list(t), sid
              for h, c in ((i, u), (j, v)):
                  if h == 's': q = c
                  else: y[h] = c
              if len({x[0] for x in y}) == len(y) and cost(y) <= s.cap: X.append((tuple(y), q))
          X = list(dict.fromkeys(X)); X = [(t, sid)] + [x for x, _ in sorted(zip(X, polish.rate(X, e0, 200, sd + 2)), key=lambda y: -vl(y[1][0], y[0][0]))[:6]]; z = polish.rate(X, e0, 1200, sd + 3); h = max(range(1, len(X)), key=lambda i: vl(z[i][0], X[i][0]))
          if vl(z[h][0], X[h][0]) < vl(z[0][0], t) + .02: break
          r = polish.rate([(t, sid), X[h]], e0, 1600, sd + 4)
          if vl(r[1][0], X[h][0]) < vl(r[0][0], t) + .01: break
          (t, sid), p0 = X[h], r[1][0]; step += 1
      out.append((p0, tuple(n for n, _ in t), sid, {n: i for n, i in t if i != s.a[n]}))
      if say and len(lams) > 1: say('    扣分 %.2f 倍：第 %d 步 %.0f%%，全額扣分 %.2f 次｜%s' % (lam, step, 100 * p0, pen(t), '、'.join('%s[%s]%s' % (n, i, '' if i == s.a[n] else '*%.1f' % ex.get((n, i), .6 * hurt.get(n, 0) + LI)) for n, i in t)))
    if say: say('  %s 爬 %d 步 → %.0f%%，扣 %.2f 次，合計%s %.2f 次｜%s' % (name(l), step, 100 * p0, pen(t), '省' if val(p0, t) > base else '多花', abs(val(p0, t) - base), ' '.join('%s[%s←%s]' % (n, i, s.a[n]) for n, i in t if i != s.a[n]) or '不換銘文'))
    return out[::-1]


def singles(s, lw, top=26, ops=None, keep=14):
    """單一銘文的改動：主力卡 × 全部會出現的銘文，看所有敵陣合計。回傳 [(估計省幾次, 卡, 銘文)]。"""
    use = collections.Counter(n for l in s.p for x in s.p[l][:3] for n in x[1]); cards = [n for n, _ in use.most_common(top)]; ids = [l for l in s.p if .03 < s.p[l][0][0] < .985]; o = s.cur()
    keys = [(n, op) for n in cards for op in ops or target.OPS if op != s.a[n] and R.IID[op] not in B.C[R.CID[n]]]; first = {(n, l): next((x for x in s.p[l] if n in x[1]), None) for n in cards for l in ids}
    for q, cut in ((14, 130), (100, keep)):
        A = [(k, l) for k in keys for l in ids if first[(k[0], l)]]; z = s.win([(l, first[(k[0], l)][1], first[(k[0], l)][2], {**s.a, k[0]: k[1]}) for k, l in A], q, 1); C = [(n, l) for n in {k[0] for k in keys} for l in ids if first[(n, l)]]; c = dict(zip(C, s.win([(l, first[x][1], first[x][2], s.a) for x in C for l in [x[1]]], q, 1))); g = collections.defaultdict(float)
        for (k, l), p in zip(A, z):
            x = first[(k[0], l)]; b = o[l][0]; e = min(1, max(0, x[0] + p - c[(k[0], l)])); alt = max((y[0] for y in s.p[l] if k[0] not in y[1]), default=0)
            g[k] += s.wt[l] * ((p - c[(k[0], l)]) * max(.2, 1 - b) if q < 90 else draft.use(b) - draft.use(max(e, alt)))
        keys = sorted(keys, key=lambda k: -g[k])[:cut]
    return [(g[k], *k) for k in keys if g[k] > .03]


def main(limit, secs):
    t0 = time.time(); idle(); d, own, st = mine(); new = draft.pool({n for n, _ in own}); s = Plan(own, new, st); lw = target.liked(); say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)
    for l in s.wt:
        for r in draft.own_rows(own, l, 12): s.add(l, r[0], r[1])
    old = json.load(open(F, encoding='utf-8')) if F.exists() else {}
    s.J0 = 0; s.refresh(); s.J0 = s.J(s.cur(), s.a); say('現在的配置：到第 %d 關約用 %.1f 次（第 %s 關平均難度）' % (END2, s.J0, '／'.join(map(str, TPS))), ' '.join('%s:%.0f' % (name(l), 100 * x[0]) for l, x in sorted(s.cur().items(), key=lambda z: z[1][0])[:32] if l < H), '｜想要的新卡一直沒出現的機率 %.0f%%' % (100 * s.q))
    if old.get('a') is not None:                            # 接著上次的計畫（已經拿到的自然就不缺了）
        for l, v in old['sh'].items():
            for t, sid in v:
                if all(n in s.a for n in t): s.add(int(l), t, sid)
        s.a.update({n: i for n, i in old['a'].items() if n in s.a}); s.log = old.get('log', []); s.refresh(); say('接著上次的計畫：%.1f 次，缺 %d 樣' % (s.J(s.cur(), s.a), sum(s.a[n] != s.now.get(n, '') for n in s.a)))
    s.sharp = old.get('sharp', 0); seen, done, it = seen0('plan'), old.get('done', 0), 0; s.done = done                       # done＝target.jsonl 前幾隊試過了；重開不必重試，每 40 輪再全部試一次

    FP = R.WORK / 'plan-found.pos'                          # 看到第幾行。存檔接續：cycle.sh 一輪一輪重開，沒在跑的時候別的程式找到的隊也要看（2026-12-26 22:30 張溫隊 98% 的解法就這樣漏掉）
    try: got2 = int(FP.read_text())
    except (OSError, ValueError): got2 = 0

    def packages():
        """target.py 算好的目標隊也當成一包改動試。"""
        nonlocal done
        try: T = [json.loads(x) for x in open(R.WORK / 'target.jsonl', encoding='utf-8') if x.strip()]
        except OSError: T = []
        out = []
        for t in T[done:]:
            nd = {a for a, _ in t['need']}
            if t['l'] in s.wt and all(n in s.a for n, _ in t['team']): out.append((t['p'], tuple(n for n, _ in t['team']), t['sid'], {n: i for n, i in t['team'] if '%s[%s]' % (n, i) in nd}, t['l']))
        done = s.done = len(T); return out + extra()

    def extra():
        """plansearch.py（省電核心上的搜尋）找到的改動。"""
        nonlocal got2
        try: L = [json.loads(x) for x in open(R.WORK / 'plan-found.jsonl', encoding='utf-8') if x.endswith('\n')]
        except OSError: return []
        out = [(p, tuple(t), sid, {n: i for n, i in ch.items() if s.a.get(n, '') != i}, l) for l, p, t, sid, ch in L[got2:] if l in s.wt and all(n in s.a for n in t) and p > min((s.p[k][0][0] if s.p.get(k) else 0) for k in ((l, l + H) if s.own(t) else (l,))) + .02]
        got2 = len(L); FP.write_text(str(got2)); return out

    def judge(X, l0=None):
        """X＝[(勝率, 隊, 兵法, 改動, 敵陣)]：每包先各自全部重算；從最好的開始，依序把其他包疊上去（同一張卡要不同銘文時，後疊的蓋掉前面的），
        疊了更省才留；最後整疊換一組種子複驗一次才收。收了以後剩下的再試，直到沒有進步。"""
        got = 0
        while X:
            V = []
            for x in X: idle(); V.append((s.trial(x[3], [(x[4], x[1], x[2])]), x))
            V.sort(key=lambda z: -z[0][0]); (g, a, r), x = V[0]; say('  各包省幾次：' + ' '.join('%s %+.2f' % (name(y[4]), q[0]) for q, y in V[:9]))
            if g < .03: break
            S = [((g, a, r), [x])]                          # 一疊一疊記下來，複驗沒過就退回前一疊
            for (g1, *_), y in V[1:9]:
                if g1 < -.3: break
                z = s.trial({**{k: v for q in S[-1][1] for k, v in q[3].items()}, **y[3]}, [(q[4], q[1], q[2]) for q in S[-1][1] + [y]])
                if z[0] > S[-1][0][0] + .03: S.append((z, S[-1][1] + [y]))
                idle()
            for (g, a, r), Y in S[::-1][:3] + S[:1]:
                g2, W = s.confirm(a, r)                     # 換一組種子再確認，避免挑到運氣好的
                if g2 > .02:
                    o = s.cur(); got += 1; ch = {n: i for n, i in a.items() if i != s.a.get(n, '')}; up = sorted((l for l in r if r[l][0] > o.get(l, (0,))[0] + .03), key=lambda l: s.wt[l] * (draft.use(r[l][0]) - draft.use(o.get(l, (0,))[0]))); t = ' '.join('%s %.0f→%.0f' % (name(l), 100 * o.get(l, (0,))[0], 100 * r[l][0]) for l in up[:12])
                    s.take(a, '%s｜%s' % (t, ' '.join('%s[%s]' % z for z in ch.items()))); say('  收 %d 包：全部省 %.2f 次（複驗 %.2f）→ 剩 %.1f 次｜%s｜換 %s' % (len(Y), g, g2, s.J(s.cur(), s.a), t, ' '.join('%s[%s]' % z for z in ch.items()) or '（不用換銘文）')); break
            else: Y = [x]
            X = [y for (gg, *_), y in V if gg > -.15 and not any(y is q for q in Y)]; idle()
        return got
    lv = 2 if any('*' in o for o in target.OPS) else 1 if any('#' in o for o in target.OPS) else 0; new_ops = [o for o in target.OPS if '*#'[lv < 2] in o]
    if lv > (old.get('sharp') or 0):                         # 第 200 關後多了 20 種「#」、第 300 關後 11 種「*」：先把每張主力卡都試一輪，再做一般搜尋
        for _ in range(3):
            idle(); K = singles(s, lw, 40, new_ops, 24); say('新銘文：' + '、'.join('%s[%s] %.2f' % (n, op, g) for g, n, op in K[:20]))
            if not judge([(0, *next(x for x in s.p[l] if n in x[1])[1:], {n: op}, l) for g, n, op in K[:12] for l in [max((l for l in s.wt if any(n in x[1] for x in s.p.get(l, []))), key=lambda l: s.wt[l] * draft.use(s.p[l][0][0]), default=None)] if l]): break
        N = s.need(); s.sharp = lv; s.save(N); s.save(keep=s.keeps()); say('還缺 %d 樣，最值錢：' % len(N) + '、'.join('%s %.2f' % ('＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1]), x[3]) for x in N[:14]))
    while time.time() - t0 < limit:
        idle()
        k = s.found()
        if k: s.refresh(); say('加入選卡時找到的 %d 隊：%.1f 次' % (k, s.J(s.cur(), s.a)))
        if s.reload(): say('接手整體配置（assign）：剩 %.1f 次，缺 %d 樣' % (s.J(s.cur(), s.a), sum(s.a[n] != s.now.get(n, '') for n in s.a)))
        if s.sync(): say('更新現況：剩 %.1f 次，缺 %d 樣' % (s.J(s.cur(), s.a), sum(s.a[n] != s.now.get(n, '') for n in s.a)))
        if it % 40 == 39: done = 0
        X = packages()
        if X: say('試 %d 個目標隊' % len(X)); judge(X)
        if it % 7 == 6:
            K = singles(s, lw); say('單一銘文：' + '、'.join('%s[%s] %.2f' % (n, op, g) for g, n, op in K[:6])); judge([(0, *s.p[l][0][1:], {n: op}, l) for g, n, op in K[:6] for l in [next((l for l in s.wt if s.p.get(l) and n in s.p[l][0][1]), None)] if l])
        if it % 9 == 8 or X and s.log:                      # 目標隊收完就先存一次缺件，挑卡挑銘文馬上用得到
            N = s.need(); bad = [x for x in N if x[0] == '銘' and x[3] < LI]
            for x in bad: s.a[x[2]] = s.now.get(x[2], '')
            if bad: s.refresh(); say('退回沒用的：' + '、'.join('%s[%s]' % (x[2], x[1]) for x in bad))
            s.save(N); s.save(keep=s.keeps()); say('還缺 %d 樣，最值錢：' % (len(N) - len(bad)) + '、'.join('%s %.2f' % ('＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1]), x[3]) for x in N[:12]))
        o = s.cur(); fr = s.freed(); same = lambda l: l in o and l + H in o and o[l][1:] == o[l + H][1:]; W = lambda l: 0 if l not in o or l >= H and same(l - H) else s.full(l) if same(l) else s.wt[l]      # 備案和正選是同一隊就當一組
        l = max(s.wt, key=lambda l: W(l) and W(l) * min(1.1, draft.use(o[l][0])) * (.25 if o[l][0] < .05 and l % H not in fr else 1) / (1 + seen[l]) ** 1.2)      # 接近 0% 的敵陣這裡搜不出方向，交給 target.py 爬坡
        seen[l] += 1; it += 1; b = o[l][0] if l in o else 0; seen1('plan', seen)
        t1 = time.time(); s.deps(); lk = s.lock(l); r = soft(s, l, int(seen[l]) - 1, say) if it % 5 else search(s, l, secs, lw, lock=lk, free=2 if it % 3 == 0 else 9); say('%s %.0f%% → %s' % (name(l), 100 * b, ' '.join('%.0f（換%d）' % (100 * p, len(ch)) for p, _, _, ch in r[:4])), '鎖 %d 張，搜 %.0f 秒' % (len(lk), time.time() - t1)); judge([(p, t, sid, ch, l) for p, t, sid, ch in list({(x[1], x[2]): x for x in r[::-1]}.values())[::-1][:3] if p > b + .02])
    N = s.need(); s.save(N); say('結束：%.1f → %.1f 次' % (s.J0, s.J(s.cur(), s.a)))


if __name__ == '__main__': main(float(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 40)
