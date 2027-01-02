"""某張卡是不是被價值表低估了（2027-01-02，使用者：陳武、鮑三娘這類優質的 A 卡要給夠權重）。
table.py 是先找最好的隊、再把隊裡的卡拿掉；沒被找進隊裡的卡算 0，所以「要圍著它組隊才有用」的卡可能算低了。
這裡反過來：同一副牌、同一組敵陣，先找沒有它的最好的隊，再規定隊裡一定要有它另外找，比兩邊差幾次。候選都不帶銘文，A 卡和對照的 S 卡用一樣的找法，才能互相比。
找到更好的隊，可能只是多找幾次運氣好，所以再把那張卡換成手上每一張別的卡（或不放），換了也一樣強的就不算它的功勞（sub）。
用法：python coretest.py run <秒數> [每批幾副牌] [只試這些卡，繁體卡名逗號分隔]；python coretest.py sub；python coretest.py show。結果累加在 WORK/coretest.jsonl。探地牢助手（8777）一打開就停下來等，電量低於 40% 收工。"""
import collections, json, random, sys, time
import rogsim as R, know, names as N, picks, table, thintest as T
from know import use

F = R.WORK / 'coretest.jsonl'; AT = (75, 110, 140, 175, 215, 260, 310, 360); EASY, HARD = .985, .03      # EASY＝沒有它也這麼穩，多一張最多省 0.015 次，不用打；HARD＝怎麼打都輸，多一張也救不了，也不用打
ACARDS = [c for c in N.CARD if N.CARD[c]['r'] == 'A' and c in R.CID and any(R.CID[c] in P for P in R.POOL.values())]
SCARDS = ['诸葛果', '张温', '庞统', '小乔', '鞠义', '王越', '吕布', '徐庶', '南华', '孟达', '廖化', '司马徽']      # 對照：價值表裡有大有小的 S


def seeds(t, k, sid):
    """把第 k 張放進一隊的每個位置（換掉一張，或多帶一張）。"""
    return [(t[:i] + (k,) + t[i + 1:], sid, 0) for i in range(len(t))] + ([(t[:i] + (k,) + t[i:], sid, 0) for i in range(len(t) + 1)] if len(t) < 8 else [])


def batch(K, seed, n, cards, rounds=3, cand=40):
    """n 副牌各在 AT 每一關遇到一組敵陣。回傳 [dict]：p＝沒有那些卡時最好的勝率；g＝{卡: 一定要帶它時最好的勝率}。"""
    W = []
    for q in range(n):
        H = T.draft(seed + q, lambda c, s: T.thin(s) if c in T.LATE else 0., ins=True, at=AT)[1]; W += [(seed + q, X, random.Random(seed + q + X).choice(R.level_ids(X)), {c: i for c, i in H[X].items() if c not in ACARDS}) for X in AT]      # A 卡先全部拿掉再一張一張加回來，每張都在同樣的牌裡比
    U = lambda o, X: collections.Counter({c: .05 + T.v(c, X) for c in o}); O = table.sweep(K, [(o, (l, X), (), U(o, X)) for _, X, l, o in W], 14, 80, 150); out, G = [], []
    for (sd, X, l, own), o in zip(W, O):
        b = o.top(3); w, m = o.stat[b[0]]; r = dict(seed=sd, X=X, l=l, p=w / m, own=len(own), g={}, t={}); out.append(r)
        if r['p'] >= EASY or r['p'] < HARD: continue
        L = list(own.items()); pos = {x: i for i, x in enumerate(L)}; r['test'] = [c for c in cards if c not in own]
        for c in r['test']:
            s = know.Srch(L + [(c, '')], X, [l], collections.Counter({**U(own, X), c: .05}), collections.Counter(), mix=.35, tag='ct'); s.must = (len(L),); s.rng.seed(time.time_ns())
            s.seeds = [x for t in b for x in seeds(tuple(pos[o.owned[i]] for i in t[0]), len(L), t[1]) if s.ok(x[0])]; G.append((s, c, r, o))
    if G:
        S = [s for s, *_ in G]; know.evals([(s, s.seeds + [s.rand() for _ in range(12)]) for s in S], 8, 0, 'ct'); know.evals([(s, s.top(5)) for s in S], 40, 1, 'ct')
        for _ in range(rounds): know.evals([(s, list(set().union(*[s.neighbors(c, max(5, int(cand / (q + 1.6)))) for q, c in enumerate(s.base(4))]))) for s in S], 8, 0, 'ct'); know.evals([(s, s.top(5)) for s in S], 40, 1, 'ct')
        know.evals([(s, s.top(2)) for s in S], 200, 2, 'ct'); J = [(tuple(s.enc[i] for i in s.top(1)[0][0]), s.top(1)[0][1], 0, r['X'], r['l']) for s, _, r, _ in G]; z = R.run(J, 400, seed0=2600 + seed % 300, tag='ct')      # 決賽換沒用過的亂數，避免挑到運氣好的
        for (s, c, r, _), x in zip(G, z): r['g'][c] = round(x['win'] / x['n'], 4); r['t'][c] = [[s.owned[i][0] for i in s.top(1)[0][0]], s.top(1)[0][1]]
    B = {id(r): (r, o) for _, _, r, o in G}.values(); z = R.run([(tuple(o.enc[i] for i in o.top(1)[0][0]), o.top(1)[0][1], 0, r['X'], r['l']) for r, o in B], 1200, seed0=2600 + seed % 300, tag='ct') if B else []
    for (r, o), x in zip(B, z): r['p'] = x['win'] / x['n']; r['best'] = [[o.owned[i][0] for i in o.top(1)[0][0]], o.top(1)[0][1]]
    for r in out: r['p'] = round(r['p'], 4); r['t'] = {c: v for c, v in r['t'].items() if r['g'][c] > r['p'] + .03}      # 只記真的變好的隊，之後看它是怎麼用的
    return out


def hand(seed, X): return {c: i for c, i in T.draft(seed, lambda c, s: T.thin(s) if c in T.LATE else 0., ins=True, at=AT)[1][X].items() if c not in ACARDS}


def sub(most=400):
    """每個「有它比較好」的隊：同一格換成手上最有用的 26 張、或不放，取最好的。結果記在 WORK/coretest-sub.jsonl：[種子, 關, 卡, 它的隊重打, 換別張最好的]。"""
    f = R.WORK / 'coretest-sub.jsonl'; done = {tuple(json.loads(x)[:3]) for x in open(f, encoding='utf-8')} if f.exists() else set(); W = [(r, c) for r in map(json.loads, open(F, encoding='utf-8')) for c in r['t'] if (r['seed'], r['X'], c) not in done][:most]; X = []
    for k, (r, c) in enumerate(W):
        own = hand(r['seed'], r['X']); t, sid = r['t'][c]; i = t.index(c); u = [(x, own.get(x, '')) for x in t]; cap = R.cap(r['X']); X.append((k, None, u, sid)); X.append((k, '', u[:i] + u[i + 1:], sid))
        for x in sorted(own, key=lambda x: (x not in r['best'][0], -T.v(x, r['X'])))[:26]:      # 沒有它時最好那隊的卡、和這一段最有用的卡
            if x not in t and sum(map(know.cost, u)) - know.cost(u[i]) + know.cost((x, own[x])) <= cap: X.append((k, x, u[:i] + [(x, own[x])] + u[i + 1:], sid))
    go = lambda Y, n, sd: [z['win'] / z['n'] for z in R.run([(tuple(know.enc(y) for y in u), sid, 0, W[k][0]['X'], W[k][0]['l']) for k, _, u, sid in Y], n, seed0=sd, tag='cs')]
    by = collections.defaultdict(list); [by[x[0]].append((a, n)) for n, (x, a) in enumerate(zip(X, go(X, 16, 2901))) if x[1] is not None]; Y = [x for x in X if x[1] is None] + [X[n] for L in by.values() for _, n in sorted(L, reverse=True)[:2]]; out = collections.defaultdict(lambda: [0., 0.])
    for x, a in zip(Y, go(Y, 240, 2902)): v = out[x[0]]; v[x[1] is not None] = max(v[x[1] is not None], a)
    with open(f, 'a', encoding='utf-8') as g: [g.write(json.dumps([W[k][0]['seed'], W[k][0]['X'], W[k][1], *map(lambda a: round(a, 4), v)], ensure_ascii=False) + '\n') for k, v in out.items()]
    return len(W)


def main(limit, n, cards):
    K = know.Know(); K.F = R.WORK / 'know-table.json'; t0 = time.time(); say = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
    while time.time() - t0 < limit:
        if T.busy(): say('探地牢助手開著，先讓出手機'); time.sleep(20); continue
        lv = table.cores()
        if lv < 40: say('手機 %d%%，收工' % lv); break
        t1 = time.time(); r = batch(K, random.SystemRandom().randrange(10 ** 9), n, cards)
        with open(F, 'a', encoding='utf-8') as f: [f.write(json.dumps(x, ensure_ascii=False) + '\n') for x in r]
        sub()
        say('這批 %d 組敵陣、要試的 %d 組，%.0f 秒，手機 %d%%（%s）' % (len(r), sum(bool(x['g']) for x in r), time.time() - t1, lv, R.CORES))
    show()


def show():
    L = [json.loads(x) for x in open(F, encoding='utf-8')]; C = [c for c in dict.fromkeys([*ACARDS, *SCARDS]) if any(c in r.get('test', ()) for r in L)]; rows = []
    f = R.WORK / 'coretest-sub.jsonl'; SUB = {(a, b, c): (p, q) for a, b, c, p, q in map(json.loads, open(f, encoding='utf-8'))} if f.exists() else {}

    def gain(r, c):
        """這張卡真正的功勞：和「沒有它時最好的隊」「把它換成別張」兩者比較好的那個比。沒做換卡檢查的先照原本的算。"""
        g, p = r['g'][c], r['p']; z = SUB.get((r['seed'], r['X'], c))
        if z: g, p = (g + z[0]) / 2, max(p, z[1])
        elif c not in r['t']: return 0.
        return max(0., use(p) - use(know.shrink(g, p, 400))) if g > p else 0.
    for c in C:
        D = collections.defaultdict(list)
        for r in L:
            if c in r.get('test', ()): D[r['X']].append(gain(r, c))
            elif r['p'] >= EASY or r['p'] < HARD: D[r['X']].append(0.)
        v = [x for y in D.values() for x in y]; m = sum(v) / len(v); rows.append((m, c, (sum((x - m) ** 2 for x in v) / len(v) / len(v)) ** .5, len(v), D))
    f = sorted(m for m, c, *_ in rows if c in ACARDS)[:max(1, sum(c in ACARDS for _, c, *_ in rows) // 2)]; f = sum(f) / len(f); print('共 %d 組敵陣；沒用的卡也會量到 %.4f（多找幾次的運氣），下面已經扣掉' % (len(L), f))
    for m, c, e, n, D in sorted(rows, key=lambda x: -x[0]): print('  %-4s %s %+.4f±%.4f（%d 組）價值表平均 %.4f　%s' % (N.c(c), N.CARD[c]['r'], m - f, e, n, sum(T.v(c, X) for X in AT) / len(AT), ' '.join('%d:%.3f' % (X, sum(D[X]) / len(D[X])) for X in AT if D[X])))


if __name__ == '__main__':
    a = sys.argv[1:] or ['show']; zh = {N.c(c): c for c in N.CARD}
    if a[0] == 'sub': print(sub(), '隊'); show()
    elif a[0] == 'run': main(float(a[1]), int(a[2]) if len(a) > 2 else 2, [zh[x] for x in a[3].split(',')] if len(a) > 3 else ACARDS + SCARDS)
    else: show()
