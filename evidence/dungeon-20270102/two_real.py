"""「同一種銘文轉給更適合的人、原本那張改裝別的」到底值不值得（2027-01-02，待修五）：換之前、換之後都用一樣的功夫重新找隊，再用沒用過的亂數打，比整段路少用幾次重置或刷新。
候選：只看最難的十組敵陣，兩步一起比，取最有幫助的幾種（pairs）。每個候選比四種：都不換、只轉給別人、只改裝、兩步都做。
用法：python -X utf8 two_real.py <放了 page.json、know.json 的複本資料夾> <關卡> [紀錄檔名] [試幾個候選]。用真的手機；不寫回任何檔。"""
import json, math, os, pathlib, sys, time, collections
W = sys.argv[1]; os.environ.update(SG_WORK=W, SG_NICE='5'); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools/dungeon/engine'))
import job, know, names as N, offer, picks, rogsim as R
use = know.use; P = json.load(open(W + '/' + (sys.argv[3] if len(sys.argv) > 3 else 'page.json'), encoding='utf-8')); own = {c: i for c, i in P['owned']}; s = int(sys.argv[2]); most = int(sys.argv[4]) if len(sys.argv) > 4 else 2
job.TL.bg = True; t0 = time.time(); say = lambda *a: print('%4.0f 秒' % (time.time() - t0), *a, flush=True)


PAIR = dict(near=10, who=(12, 48), what=(12, 48))


def pairs(K, own, stage, ins, raw):
    """找候選：最難的幾組敵陣裡，「h 轉給同隊的 c、原本那張 a 改裝 x」兩步一起換最有幫助的 raw 種。回傳 [(a, c, x)]。"""
    pts = picks.slim(know.points(stage, picks.horizon(stage))); base = K.base(pts, own); near = sorted((p for p in pts if base[p][1] and base[p][0] < picks.WEAK), key=lambda p: -pts[p] * use(base[p][0]))[:PAIR['near']]; bad = lambda i, c: R.IID[i] in picks.B.C[R.CID[c]]; room = lambda u, p: sum(map(know.cost, u)) <= R.cap(p[1]); hit = lambda T, n: [x for a in range(0, len(T), max(60, 12000 // n)) for x in K.rate(T[a:a + max(60, 12000 // n)], n, 2840 + n, 'tr', keep=False)]; sc = lambda v: v[0] + .02 * math.tanh(v[1] / 3)
    fav = collections.Counter(); [fav.update({i: picks.late_ins(c, i) for i in v}) for c, v in picks.LINS.items()]; top = [i for i, _ in fav.most_common() if i in ins][:18]; ins = set(ins)

    def sift(V, ns, key, most):
        """V＝{改法: (評估點, 隊, 兵法)}；一輪一輪打，每個 key 留最好的幾種。回傳 {改法: 大約的勝率}。"""
        for r, n in enumerate(ns):
            z = dict(zip(V, hit(list(V.values()), n))); by = collections.defaultdict(list); [by[key(k)].append((sc(v), k)) for k, v in z.items()]; V = {k: V[k] for L in by.values() for _, k in sorted(L, reverse=True)[:most[r]]}
        return {k: z[k][0] for k in V}
    try:
        V = {}
        for p in near:
            t, sid = base[p][1:3]
            for a, h in t:
                for c, g in t:
                    if h in ins and c != a and g != h and not bad(h, c): u = tuple((x, '' if x == a else h if x == c else y) for x, y in t); V[(p, a, c)] = (p, u, sid)
        V = {k: v for k, v in V.items() if room(v[1], v[0])}
        if not V: return []
        who = sift(V, PAIR['who'], lambda k: k[:2], (2, 1)); V = {}
        for p, a, c in who:
            t, sid = base[p][1:3]; h = own[a]; mine = [i for i, _ in sorted(picks.LINS.get(a, {}).items(), key=lambda x: -x[1]) if i in ins][:8]
            for x in dict.fromkeys(mine + top):
                if x != h and not bad(x, a) and not picks.better(h, x): u = tuple((y, x if y == a else h if y == c else i) for y, i in t); V[(p, a, c, x)] = (p, u, sid)
        what = sift({k: v for k, v in V.items() if room(v[1], v[0])}, PAIR['what'], lambda k: k[:3], (3, 2)); sum_ = collections.Counter()
        for (p, a, c, x), v in what.items(): sum_[(a, c, x)] += pts[p] * max(0., use(base[p][0]) - use(know.shrink(v, base[p][0], PAIR['what'][-1])))
        return [k for k, _ in sum_.most_common(raw)]
    except job.Halt: return None


def lib(o, rounds=4):
    """換成持牌 o 的隊庫：舊隊改成新的銘文重打，再替每一組敵陣重新找隊（已經有 99% 的不用找）。"""
    K = know.Know(); K.save = lambda *a, **k: None; K.sync(o, pts, 'tr'); K.sweep([(o, p, ()) for p in pts], rounds, 40, 30, 'tr', stop=.99); return K


pts = picks.slim(know.points(s, picks.horizon(s))); K = know.Know(); K.save = lambda *a, **k: None; K.sync(own, pts, 'tr'); b = K.base(pts, own)
near = sorted((p for p in pts if b[p][1] and b[p][0] < picks.WEAK), key=lambda p: -pts[p] * use(b[p][0]))[:12]; ins = [i for i in offer.off_names(s).values() if i in R.IID]
say('第 %d 關，%d 張，這段預期用掉 %.2f 次，最難的 %d 組佔 %.2f 次' % (s, len(own), K.spend(pts, b), len(near), sum(pts[p] * use(b[p][0]) for p in near)))
L = pairs(K, own, s, ins, most); say('候選', '；'.join('%s 從%s轉給%s、%s改裝%s' % (N.i(own[a]), N.c(a), N.c(c), N.c(a), N.i(x)) for a, c, x in L))
V = {'都不換': {}}
for a, c, x in L: V[('轉', a, c)] = {c: own[a]}; V[('改', a, x)] = {a: x}; V[('兩步', a, c, x)] = {a: x, c: own[a]}
T = {}
for k, ch in V.items(): o = {**own, **ch}; Q = lib(o); T[k] = {p: [(p, r[1], r[2]) for r in Q.top(p, o, 4 if p in near else 2)] for p in pts}; say('找完', len(T), '／', len(V))
sd = K.turn(); z = {}
for n, ps in ((600, near), (200, [p for p in pts if p not in near])):
    X = list(dict.fromkeys(x for k in T for p in ps for x in T[k][p]))
    for a in range(0, len(X), 12000 // n): Y = X[a:a + 12000 // n]; z.update(zip(Y, (w for w, _ in K.rate(Y, n, sd, 'tr', keep=False))))
val = {k: {p: max((z[x] for x in T[k][p]), default=0) for p in pts} for k in T}; tot = lambda k, ps: sum(pts[p] * use(val[k][p]) for p in ps)
say('重新找隊之後：都不換 %.2f 次（最難的 %d 組 %.2f）' % (tot('都不換', pts), len(near), tot('都不換', near))); g = lambda k: (tot('都不換', pts) - tot(k, pts), tot('都不換', near) - tot(k, near))
for a, c, x in L: print('  %s 從%s轉給%s %+.2f；%s改裝%s %+.2f；兩步都做 %+.2f（只看最難的 %+.2f）→ 比一步多 %+.2f' % (N.i(own[a]), N.c(a), N.c(c), g(('轉', a, c))[0], N.c(a), N.i(x), g(('改', a, x))[0], *g(('兩步', a, c, x)), g(('兩步', a, c, x))[0] - max(0, g(('轉', a, c))[0], g(('改', a, x))[0])))
