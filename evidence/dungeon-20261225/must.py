"""指定關鍵卡的爬坡：機制上看好某張卡（例：凌操剋賀齊隊的第 5 回合齊上）時，規定隊裡一定要有它，再從低關數一路爬上來。
全敗時用「多撐幾回合、多打死幾張」指方向，不再只看剩餘卡數。結果附加到 WORK/target.jsonl（和 target.py 同格式，plan.py 會自動拿去試）。
用法：python must.py <敵陣,敵陣> <一定要有的卡,卡；- 代表不指定，只用新的指方向方式> <每段秒數> [起始關數，預設 120] [最多缺幾樣，預設 7]"""
import json, random, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, draft, fast, target, climb


class Must(target.Dream):
    must = ()                                              # 一定要有的卡（項目根編號）；換銘文也算

    def ok(s, t):
        r = {s.root[i] for i in t}; return all(m in r for m in s.must) and super().ok(t)

    def rand(s):
        r = s.rng
        while True:
            t = list(s.must); w = {i: s.pw[i] for i in range(s.nb) if i not in t}; n = r.randint(6, 8)
            while w and len(t) < n:
                i = r.choices(list(w), list(w.values()))[0]; del w[i]
                if sum(s.c[q] for q in t + [i]) <= s.cap: t.append(i)
            r.shuffle(t)
            if s.ok(tuple(t)): return (tuple(t), r.choices(s.sids, s.sw)[0], s.gates[0])

    def eval(s, cands, per, block):
        todo = [c for c in dict.fromkeys(cands) if (c, block) not in s.stat]
        if not todo: return
        res = R.run([(tuple(s.enc[i] for i in t), sid, g, s.stage, s.lids[0]) for t, sid, g in todo], per, seed0=1000 + block, tag=s.tag); s.fights += len(todo) * per
        for c, o in zip(todo, res):
            s.stat[(c, block)] = (o['win'], o['n']); a = s.stat.setdefault(c, [0, 0]); a[0] += o['win']; a[1] += o['n']; b = s.mar.setdefault(c, [0., 0]); b[0] += ((8 - o['left_up']) * .8 + .5 * (min(o['round'], 30) - 8)) * o['n']; b[1] += o['n']


def main(l, cards, secs, start=120, mx=7):
    own = [tuple(x) for x in B.load()['owned']]; new = draft.pool({n for n, _ in own}); lw = target.liked(); t0 = time.time(); steps = [s for s in climb.STEPS if start <= s <= draft.TL(l)]; pops = [[], [], []]; out = []; i = low = 0
    names = [n for n, _ in own] + new; print('%s%d 一定要有 %s' % (R.ROG[l].get('name'), l, '、'.join(cards) or '（不指定）'), flush=True)
    while i < len(steps):
        T = steps[i]

        def one(k):
            o = Must(own, new, T, [l], lw, tag='mu%d' % k, mix=(.3, .5, .7)[k]); o.maxneed = mx; o.must = tuple(names.index(c) for c in cards); o.rng.seed(time.time_ns() + k)
            return o, o.search(seeds=[c for c in pops[k] if o.ok(c[0])], wide=100 if pops[k] else 700, secs=secs, final=300)
        with ThreadPoolExecutor(3) as ex: V = list(ex.map(one, range(3)))
        mine = [list(dict.fromkeys([c for _, c in r] + o.top(20))) for o, r in V]; pops = [list(dict.fromkeys(mine[k] + [c for q in range(3) if q != k for c in mine[q][:8]])) for k in range(3)]; o = V[0][0]
        p, c = max(((p, c) for _, r in V for p, c in r), key=lambda x: x[0]); out.append((T, p, c)); print('  第%d關 %.0f%%（%s）%s' % (T, 100 * p, '/'.join('%.0f' % (100 * r[0][0]) for _, r in V), target.show(o, c)), flush=True)
        if p < .12:
            low += 1
            if low >= 3: break
        else: i += 1; low = 0
        climb.idle()
    o = V[0][0]; T, p, c = next((x for x in out[::-1] if x[1] >= .3), out[-1]); p2, c2, L = target.prune(o, c, T)
    print('  → 第%d關 %.0f%%，缺 %d 樣：%s｜%s（%.0f 秒）' % (T, 100 * p2, len(L), '、'.join('%s%s' % (a, '' if b is None else '（少了掉 %.0f）' % (100 * b)) for a, b in L), target.show(o, c2), time.time() - t0), flush=True)
    if p2 >= .3 and T >= 295:
        with open(R.WORK / 'target.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(dict(l=l, T=T, p=round(p2, 3), sid=c2[1], team=[list(o.owned[i]) for i in c2[0]], need=[[a, None if b is None else round(b, 3)] for a, b in L], path=[[a, round(b, 3)] for a, b, _ in out], t=time.strftime('%m-%d %H:%M')), ensure_ascii=False) + '\n')


if __name__ == '__main__':
    for l in map(int, sys.argv[1].split(',')): main(l, [c for c in sys.argv[2].split(',') if c != '-'], float(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 120, int(sys.argv[5]) if len(sys.argv) > 5 else 7)
