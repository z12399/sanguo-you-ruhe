"""從持有的卡（每張一個銘文）找對指定關數／敵陣的最佳上場陣容、順序與兵法。
owned＝[(卡名, 銘文名或''), ...]；lids＝敵陣 id 清單（多組就平均）。"""
import random, time, rogsim as R

ALLSID = [16, 8, 1, 3, 5, 6, 7, 2, 4, 9, 11, 10, 12, 13, 14, 15]


class Opt:
    def __init__(self, owned, stage, lids, tag='opt', sids=ALLSID, gates=(0,), cap=None, weights=None):
        self.owned = [(n, i or '') for n, i in owned]
        self.enc = [R.deck([(n, i)])[0] for n, i in self.owned]
        self.c = [R.cost([e]) for e in self.enc]
        self.stage, self.lids, self.tag = stage, list(lids), tag
        self.sids, self.gates = list(sids), list(gates)
        self.cap = cap or R.cap(stage)
        self.stat = {}                     # (lineup, sid, gate) -> [wins, n]
        self.rng = random.Random(stage * 7 + len(owned))
        self.fights = 0

    def ok(self, t):
        ids = [self.enc[i][0] for i in t]
        return 1 <= len(t) <= 8 and len(set(ids)) == len(ids) and sum(self.c[i] for i in t) <= self.cap

    def eval(self, cands, per, block):
        """每個候選對每個敵陣打 per 場；同一 block 用同一組種子。已打過同 block 的略過。"""
        todo = [c for c in dict.fromkeys(cands) if (c, block) not in self.stat]
        if not todo: return
        J = [(tuple(self.enc[i] for i in t), s, g, self.stage, l) for t, s, g in todo for l in self.lids]
        res = R.run(J, per, seed0=1000 + block, tag=self.tag)
        self.fights += len(J) * per
        m = len(self.lids)
        for q, c in enumerate(todo):
            x = res[q * m:(q + 1) * m]
            w, n = sum(o['win'] for o in x), sum(o['n'] for o in x)
            self.stat[(c, block)] = (w, n)
            a = self.stat.setdefault(c, [0, 0]); a[0] += w; a[1] += n

    def score(self, c):
        w, n = self.stat[c]
        return (w + 1) / (n + 2) - 0.5 / (n + 4) ** .5     # 場數少的保守估

    def top(self, k):
        keys = [c for c in self.stat if isinstance(c[0], tuple) and len(c) == 3]
        return sorted(keys, key=self.score, reverse=True)[:k]

    def rand(self):
        r = self.rng
        while True:
            idx = list(range(len(self.owned))); r.shuffle(idx); t = []
            for i in idx:
                if self.ok(tuple(t + [i])): t.append(i)
            if len(t) > 5 and r.random() < .25: t.pop()
            if self.ok(tuple(t)): return (tuple(t), r.choice(self.sids[:6]), r.choice(self.gates))

    def neighbors(self, c, k):
        t, s, g = c; r = self.rng; out = set(); tries = 0
        while len(out) < k and tries < k * 20:
            tries += 1; u = list(t); a = r.random(); s2, g2 = s, g
            bench = [i for i in range(len(self.owned)) if i not in t]
            if a < .42 and bench: u[r.randrange(len(u))] = r.choice(bench)
            elif a < .62 and len(u) > 1:
                i, j = r.sample(range(len(u)), 2); u[i], u[j] = u[j], u[i]
            elif a < .76 and len(u) > 1:
                x = u.pop(r.randrange(len(u))); u.insert(r.randrange(len(u) + 1), x)
            elif a < .86 and bench: u.insert(r.randrange(len(u) + 1), r.choice(bench))
            elif a < .90 and len(u) > 4: u.pop(r.randrange(len(u)))
            elif a < .97 or len(self.gates) == 1: s2 = r.choice(self.sids)
            else: g2 = r.choice(self.gates)
            u = tuple(u)
            if self.ok(u): out.add((u, s2, g2))
        return out

    def search(self, seeds=(), iters=5, wide=300, per0=None, secs=60, final=400, quiet=False):
        m = len(self.lids); t0 = time.time()
        p1 = per0 or max(1, 12 // m); p2 = max(1, 48 // m); p3 = max(1, 160 // m)
        start = [c for c in seeds if self.ok(c[0])]
        self.eval(start + [self.rand() for _ in range(wide)], p1, 0)
        self.eval(self.top(40), p2, 1)
        for it in range(iters):
            base = self.top(14); cand = set()
            for q, c in enumerate(base): cand |= self.neighbors(c, max(6, int(wide * 1.6 / (q + 3))))
            self.eval(list(cand), p1, 0)
            self.eval(self.top(45), p2, 1)
            self.eval(self.top(12), p3, 2)
            if time.time() - t0 > secs: break
        fin = self.top(8)
        fp = max(1, final // m)
        self.eval(fin, fp, 9)
        rows = sorted(((self.stat[(c, 9)][0] / self.stat[(c, 9)][1], c) for c in fin), key=lambda x: -x[0])
        if not quiet:
            print('第%d關 統率上限%d 敵陣%s｜%d 場 %.0f 秒' % (self.stage, self.cap, self.lids if m < 6 else '%d 組' % m, self.fights, time.time() - t0))
            for p, c in rows[:5]: print('  %.1f%%' % (100 * p), self.text(c))
        return rows

    def text(self, c):
        t, s, g = c
        return '兵法%d%s 統%d ' % (s, '第%d起' % g if g else '', sum(self.c[i] for i in t)) + '、'.join(
            self.owned[i][0] + ('[%s]' % self.owned[i][1] if self.owned[i][1] else '') for i in t)

    def names(self, c): return [self.owned[i] for i in c[0]]


def index(owned, names):
    """卡名順序 → 索引 tuple"""
    pos = {n: k for k, (n, _) in enumerate(owned)}
    return tuple(pos[n] for n in names)
