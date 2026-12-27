"""目標隊：假設「還沒拿到的卡」和「會出現的銘文」都能選，這組敵陣在規劃關數到底打不打得過；打得過的話，真正缺哪幾樣。
做法和 climb.py 一樣從低關數一路爬上來（三個島），只是多一種改法：換隊裡任一張卡的銘文。最後把拿掉也沒差的項目逐一退回現在的樣子，剩下的就是缺的東西。
後段每種銘文平均還會看到 5～6 次、每張沒拿到的卡約 3 次，所以缺 3～5 樣是湊得到的。結果附加在 WORK/target.jsonl。
用法：python target.py <敵陣,敵陣> <每段秒數> [最多缺幾樣，預設 9]"""
import collections, json, random, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, draft, fast, climb, offer


def star():
    """第 300 關後有沒有真的開出過「*」（設定檔第 8 級，11 種）。開過才放進規劃，免得計畫去等拿不到的東西。"""
    try: return any(o.endswith('*') for e in json.load(open(R.WORK / 'run.json', encoding='utf-8'))['log'] if 'ins' in e for o in e.get('opts', []))      # 卡名也有星號（魔*孟获），所以只看銘文的候選、而且要在字尾
    except Exception: return False


OPS = sorted(set(offer.off_names(302 if star() else 250).values()))      # 第 200 關後：五階 68、六階 35、「#」20，共 123 種；看到「*」以後 134 種


def liked():
    """各銘文先試的權重：insgain.py 量過有幫助的多試一點。"""
    w = {o: 3. if o[-1] in '#*' else 1. for o in OPS}               # 「#」級第 200 關後才拿得到，還沒量過，先多試
    try:
        for n, o, g in json.load(open(R.WORK / 'insgain.json', encoding='utf-8')):
            if o in w: w[o] += min(4, 3 * max(0, g))
    except Exception: pass
    return w


class Dream(fast.Fast):
    """項目＝現有的牌＋還沒拿到的卡（無銘文）＋任何卡換上任何會出現的銘文。need＝每個項目還缺幾樣（卡、銘文各算一樣）。"""
    maxneed = 9

    def __init__(s, own, new, stage, lids, lw, **k):
        base = list(own) + [(c, '') for c in new]; super().__init__(base, stage, lids, **k); s.nb, s.m0 = len(base), len(own); s.need = [0] * len(own) + [1] * len(new); s.root = list(range(s.nb)); s.vars, s.vw = [], []
        for q, (n, i0) in enumerate(base):
            v = []
            for op in OPS:
                if op != i0 and R.IID[op] not in B.C[R.CID[n]]:
                    e = R.deck([(n, op)])[0]; v.append(len(s.owned)); s.owned.append((n, op)); s.enc.append(e); s.c.append(R.cost([e])); s.need.append(s.need[q] + 1); s.root.append(q)
            s.vars.append(v); s.vw.append([lw[s.owned[i][1]] for i in v])

    def ok(s, t): return sum(s.need[i] for i in t) <= s.maxneed and super().ok(t)

    def pick(s, bench, bw):
        q = s.rng.choices(bench, bw)[0]; return s.rng.choices(s.vars[q], s.vw[q])[0] if s.vars[q] and s.rng.random() < .35 else q

    def _nb(s, c, k):
        t, sid, g = c; r = s.rng; out = set(); tries = 0; cur = {s.root[i] for i in t}; bench = [i for i in range(s.nb) if i not in cur]; bw = [s.pw[i] for i in bench]
        while len(out) < k and tries < k * 20:
            tries += 1; u = list(t); a = r.random(); s2 = sid; j = r.randrange(len(u))
            if a < .30: q = s.root[u[j]]; u[j] = q if r.random() < .15 or not s.vars[q] else r.choices(s.vars[q], s.vw[q])[0]
            elif a < .60: u[j] = s.pick(bench, bw)
            elif a < .71 and len(u) > 1: i, j = r.sample(range(len(u)), 2); u[i], u[j] = u[j], u[i]
            elif a < .81 and len(u) > 1: x = u.pop(j); u.insert(r.randrange(len(u) + 1), x)
            elif a < .89: u.insert(r.randrange(len(u) + 1), s.pick(bench, bw))
            elif a < .92 and len(u) > 4: u.pop(j)
            elif a < .96 and len(u) > 1: u.pop(j); u.insert(r.randrange(len(u) + 1), s.pick(bench, bw))
            else: s2 = r.choices(s.sids, s.sw)[0]
            u = tuple(u)
            if s.ok(u): out.add((u, s2, g))
        return out

    def rand(s):
        r = s.rng
        while True:
            w = {i: s.pw[i] for i in range(s.nb)}; t = []
            while w and len(t) < 8:
                i = r.choices(list(w), list(w.values()))[0]; del w[i]
                if s.ok(tuple(t + [i])): t.append(i)
            if s.ok(tuple(t)): return (tuple(t), r.choices(s.sids, s.sw)[0], s.gates[0])


def show(o, c): return '兵法%d ' % c[1] + '、'.join(('＋' if o.root[i] >= o.m0 else '') + o.owned[i][0] + ('[%s%s]' % (o.owned[i][1], '←' + (o.owned[o.root[i]][1] or '無') if i != o.root[i] and o.root[i] < o.m0 else '') if o.owned[i][1] else '') for i in c[0])


def prune(o, c, T, n=600, slack=.015):
    """逐一把「換銘文」退回現在的樣子，勝率掉不到 slack 就真的退回。回傳 (勝率, 隊, [(缺的東西, 沒有它會掉多少)])。"""
    f = lambda X, sd: [z['win'] / z['n'] for z in R.run([(tuple(o.enc[i] for i in t), s, 0, T, o.lids[0]) for t, s, _ in X], n, seed0=sd, tag=o.tag)]
    while True:
        J = [i for i, x in enumerate(c[0]) if x != o.root[x]]; X = [c] + [(c[0][:i] + (o.root[c[0][i]],) + c[0][i + 1:], *c[1:]) for i in J]; p = f(X, 77); b = max(range(1, len(X)), key=lambda q: p[q]) if J else 0
        if J and p[b] >= p[0] - slack: c = X[b]; continue
        L = [(o.owned[x][0] + '[%s]' % o.owned[x][1], p[0] - p[1 + J.index(i)]) for i, x in enumerate(c[0]) if i in J] + [('＋' + o.owned[o.root[x]][0], None) for x in c[0] if o.root[x] >= o.m0]
        return p[0], c, L


def climb2(own, new, l, secs, maxneed=9, tag='tg', stop=None):
    """回傳 (物件, [(關數, 勝率, 隊)])。"""
    lw = liked(); steps, X = climb.begin(own, l, tag); steps = [s for s in steps if s <= (stop or 999)]; pos = {n: i for i, (n, _) in enumerate(own)}; seeds = [(tuple(pos[n] for n in t), s, 0) for _, t, s in X]; pops = [seeds] * 3; out = []; i = low = 0; ban = X[0][2]
    print('%s%d 起點第%d關 互試 %.0f%%' % (R.ROG[l].get('name'), l, steps[0], 100 * X[0][0]), flush=True)
    while i < len(steps):
        T = steps[i]

        def one(k):
            o = Dream(own, new, T, [l], lw, tag='%s%d' % (tag, k), mix=(.3, .5, .4)[k]); o.maxneed = maxneed; o.rng.seed(time.time_ns() + k)
            if k == 2: fast.other(o, ban)
            return o, o.search(seeds=[c for c in pops[k] if o.ok(c[0]) and c[1] in o.sids], wide=100, secs=secs, final=300)
        with ThreadPoolExecutor(3) as ex: V = list(ex.map(one, range(3)))
        mine = [list(dict.fromkeys([c for _, c in r] + o.top(20))) for o, r in V]; pops = [list(dict.fromkeys(mine[k] + [c for q in range(3) if q != k for c in mine[q][:8]])) for k in range(3)]; o = V[0][0]
        p, c = max(((p, c) for _, r in V for p, c in r), key=lambda x: x[0]); out.append((T, p, c)); print('  第%d關 %.0f%%（%s）%s' % (T, 100 * p, '/'.join('%.0f' % (100 * r[0][0]) for _, r in V), show(o, c)), flush=True)
        if p < .12:
            low += 1
            if low >= 2: break
        else: i += 1; low = 0
        climb.idle()
    return V[0][0], out


if __name__ == '__main__':
    own = [tuple(x) for x in B.load()['owned']]; new = draft.pool({n for n, _ in own}); mx = int(sys.argv[3]) if len(sys.argv) > 3 else 9
    for l in map(int, sys.argv[1].split(',')):
        t0 = time.time(); o, out = climb2(own, new, l, float(sys.argv[2]), mx, stop=draft.TL(l)); T, p, c = next((x for x in out[::-1] if x[1] >= .3), out[-1]); p2, c2, L = prune(o, c, T)      # 只算到規劃關數，勝率才能和現有的隊直接比
        print('  → 第%d關 %.0f%%，缺 %d 樣：%s｜%s（%.0f 秒）' % (T, 100 * p2, len(L), '、'.join('%s%s' % (a, '' if b is None else '（少了掉 %.0f）' % (100 * b)) for a, b in L), show(o, c2), time.time() - t0), flush=True)
        with open(R.WORK / 'target.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(dict(l=l, T=T, p=round(p2, 3), sid=c2[1], team=[list(o.owned[i]) for i in c2[0]], need=[[a, None if b is None else round(b, 3)] for a, b in L], path=[[a, round(b, 3)] for a, b, _ in out], t=time.strftime('%m-%d %H:%M')), ensure_ascii=False) + '\n')
