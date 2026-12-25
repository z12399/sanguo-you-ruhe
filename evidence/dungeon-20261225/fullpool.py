"""全卡池逐敵陣搜尋：卡、銘文、順序、兵法一起找，統計各敵陣好陣容裡常出現的卡。
用法：python fullpool.py <關數> <分片> <總片數> <每敵秒數>  結果 WORK/fp<關>-<片>.json"""
import collections, json, math, random, sys, time
import rogsim as R, opt

st, part, k, secs = (int(x) for x in sys.argv[1:5])
INSC = ['神速', '还魂', '冥阵', '豪气', '重生5', '假死5', '多重5', '缓速', '天罡', '花魂', '城主']
if st > 55: INSC += ['幻化!', '贪狼!', '悟法!', '七杀!', '神农!']
POOLS = sys.argv[6] if len(sys.argv) > 6 else ''          # 指定只用哪些卡池（例如 012）
pools = {int(x) for x in POOLS} if POOLS else {0, 1} if st <= 50 else ({0, 1, 2} if st <= 100 else {0, 1, 2, 3})
C = R.conflicts()
ids = sorted(set().union(*(R.POOL[p] for p in pools)))
prior = {}
for r in json.load(open(R.WORK / 'sweep80.json', encoding='utf-8')):
    prior[r[1]] = max(prior.get(r[1], 0), r[0])
W = {i: math.exp((prior.get(R.NAME[i], 45) - 45) / 7) for i in ids}
OKI = {i: [R.IID[n] for n in INSC if R.IID[n] not in C[i]] for i in ids}


class Full(opt.Opt):
    def __init__(s, stage, lid, tag):
        s.stage, s.lids, s.tag, s.sids, s.gates = stage, [lid], tag, opt.ALLSID, [0]
        s.cap = R.cap(stage); s.stat = {}; s.mar = {}; s.div, s.double = 2, 0.; s.rng = random.Random(stage * 1000 + lid); s.fights = 0

    def ok(s, t):
        return 4 <= len(t) <= 8 and len({x[0] for x in t}) == len(t) and R.cost(t) <= s.cap

    def draw(s): 
        i = s.rng.choices(ids, [W[x] for x in ids])[0] if s.rng.random() < .7 else s.rng.choice(ids)
        return (i, R.STAR[i], s.rng.choice(OKI[i]))

    def eval(s, cands, per, block):
        todo = [c for c in dict.fromkeys(cands) if (c, block) not in s.stat]
        if not todo: return
        res = R.run([(c[0], c[1], c[2], s.stage, s.lids[0]) for c in todo], per, seed0=1000 + block, tag=s.tag)
        s.fights += len(todo) * per
        for c, o in zip(todo, res):
            s.stat[(c, block)] = (o['win'], o['n']); a = s.stat.setdefault(c, [0, 0]); a[0] += o['win']; a[1] += o['n']

    def rand(s):
        t = ()
        for _ in range(30):
            u = t + (s.draw(),)
            if len({x[0] for x in u}) == len(u) and R.cost(u) <= s.cap and len(u) <= 8: t = u
        return (t, s.rng.choice([16, 8, 1, 3, 5, 6, 7]), 0)

    def neighbors(s, c, n):
        r = s.rng; out = set(); t0, sid0, g = c; tries = 0
        while len(out) < n and tries < n * 20:
            tries += 1; u = list(t0); sid = sid0; a = r.random()
            if a < .45: u[r.randrange(len(u))] = s.draw()
            elif a < .60: j = r.randrange(len(u)); u[j] = (u[j][0], u[j][1], r.choice(OKI[u[j][0]]))
            elif a < .74: i, j = r.sample(range(len(u)), 2); u[i], u[j] = u[j], u[i]
            elif a < .83: x = u.pop(r.randrange(len(u))); u.insert(r.randrange(len(u) + 1), x)
            elif a < .92: u.insert(r.randrange(len(u) + 1), s.draw())
            elif a < .95: u.pop(r.randrange(len(u)))
            else: sid = r.choice(s.sids)
            u = tuple(u)
            if s.ok(u): out.add((u, sid, g))
        return out

    def text(s, c): return '兵法%d 統%d %s' % (c[1], R.cost(c[0]), R.show(c[0]))


out = {}
for l in ([int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else R.level_ids(st))[part::k]:
    o = Full(st, l, 'fp%d_%d' % (st, part))
    r = o.search(iters=99, wide=500, per0=10, secs=secs, final=400, quiet=True)
    best = r[0][0]
    good = [c for c in o.top(300) if o.stat[c][1] >= 50 and o.stat[c][0] / o.stat[c][1] >= best - .12]
    cnt = collections.Counter(R.NAME[x[0]] for c in good for x in c[0])
    out[l] = dict(best=best, top=[[p, c] for p, c in r], good=[[o.stat[c][0] / o.stat[c][1], c] for c in good[:120]])
    print('%d %d %s 最佳 %.0f%% %s\n      常見（%d 隊）：%s' % (st, l, R.ROG[l].get('name'), 100 * best, o.text(r[0][1]), len(good),
          ' '.join('%s%d' % (n, 100 * v / len(good)) for n, v in cnt.most_common(12))), flush=True)
    json.dump(out, open(R.WORK / ('fp%d-%d%s%s.json' % (st, part, 'x' if len(sys.argv) > 5 else '', POOLS)), 'w'))
