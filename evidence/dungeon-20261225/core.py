"""固定機制核心的搜尋：隊裡一定要有這幾張（連銘文一起固定），其餘位置自由換卡、換銘文、換兵法，直接看這套機制在規劃關數的上限。
用法：python core.py <敵陣,敵陣> "<卡[銘文]、卡…>;<另一套核心>" <每套秒數> [關數，預設 318] [最多缺幾樣，預設 9]
結果附加到 WORK/target.jsonl（plan.py 會自動拿去試），畫面印每套核心的最好隊。"""
import json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, draft, target, must


class Core(must.Must):
    core = ()
    def ok(s, t): return all(i in t for i in s.core) and target.Dream.ok(s, t)

    def rand(s):
        r = s.rng; no = {s.root[i] for i in s.core}
        while True:
            t = list(s.core); w = {i: s.pw[i] for i in range(s.nb) if i not in no}; n = r.randint(6, 8)
            while w and len(t) < n:
                i = r.choices(list(w), list(w.values()))[0]; del w[i]
                if r.random() < .3 and s.vars[i]: i = r.choices(s.vars[i], s.vw[i])[0]
                if sum(s.c[q] for q in t + [i]) <= s.cap: t.append(i)
            r.shuffle(t)
            if s.ok(tuple(t)): return (tuple(t), r.choices(s.sids, s.sw)[0], s.gates[0])


def parse(x): return [m.groups('') for m in (re.match(r'([^\[]+)(?:\[(.*)\])?$', y) for y in x.split('、'))]


def seeds(o, core, l):
    """全局計畫裡這組敵陣和幾組相近敵陣的隊，把核心卡塞進去當起點。"""
    d = json.load(open(R.WORK / 'plan.json', encoding='utf-8')); fin = {n: i for n, i in o.owned[:o.nb]}; fin.update(d['a']); ix = {tuple(x): i for i, x in enumerate(o.owned)}; out = []; cn = [n for n, _ in core]
    for k, (p, t, sid) in ((k, x[:3]) for k, x in d['p'].items() if k in (str(l), '337', '334', '336', '323', '330')):
        try: v = [ix[(n, fin[n])] for n in t if n not in cn]
        except KeyError: continue
        for cut in range(len(v) + 1):
            u = tuple(list(o.core) + v[:len(v) - cut]); w = tuple(v[:len(v) - cut] + list(o.core))
            for z in (u, w):
                if len(z) <= 8 and o.ok(z): out.append((z, sid, 0))
            if out and cut > 5: break
    for x in [y for f in ('target.jsonl', 'core-found.jsonl') if (R.WORK / f).exists() for y in open(R.WORK / f, encoding='utf-8')]:      # 以前爬坡和固定核心找到的同一組敵陣的隊
        x = json.loads(x)
        if x['l'] != l: continue
        try: v = [ix[tuple(y)] if y[0] not in cn else next(i for i in o.core if o.owned[i][0] == y[0]) for y in x['team']]
        except KeyError: continue
        v = tuple(v + [i for i in o.core if i not in v]); out += [(z, x['sid'], 0) for z in (v, v[:4] + v[5:]) if len(z) <= 8 and o.ok(z)]
    return out


def pack(l, team, sid, slack=.015, say=print):
    """把一支隊整理成「一包改動」交給 plan.py：銘文和全局計畫不同的逐一退回計畫的配置，勝率掉不到 slack 就真的退回；剩下的才是這隊非換不可的。"""
    import plan
    d = json.load(open(R.WORK / 'plan.json', encoding='utf-8')); fin = {n: i for n, i in (tuple(x) for x in B.load()['owned'])}; fin.update(d['a']); t = [tuple(x) for x in team]
    f = lambda X, sd: [sum(z['win'] / z['n'] for z in p) / len(plan.TPS) for z0 in [R.run([(tuple(R.deck(x)), sid, 0, T, l) for T in plan.TPS for x in X], 500, seed0=sd, tag='pk')] for p in [[z0[i + len(X) * j] for j in range(len(plan.TPS))] for i in range(len(X))]]
    while True:
        J = [i for i, (n, o) in enumerate(t) if o != fin.get(n, '')]; X = [t] + [t[:i] + [(t[i][0], fin.get(t[i][0], ''))] + t[i + 1:] for i in J]; p = f(X, 77)
        if not J: break
        b = max(range(1, len(X)), key=lambda q: p[q])
        if p[b] < p[0] - slack: break
        t = X[b]
    ch = {n: o for n, o in t if o != fin.get(n, '')}; say('  → 兩關平均 %.0f%%，非換不可：%s｜兵法%d %s' % (100 * p[0], '、'.join('%s[%s]（少了掉 %.0f）' % (t[i][0], t[i][1], 100 * (p[0] - p[1 + k])) for k, i in enumerate(J)) or '無', sid, '、'.join('%s[%s]' % x if x[1] else x[0] for x in t)), flush=True)
    with open(R.WORK / 'plan-found.jsonl', 'a', encoding='utf-8') as g: g.write(json.dumps([l, round(p[0], 3), [n for n, _ in t], sid, ch], ensure_ascii=False) + '\n')
    return p[0], t, ch


def main(l, core, secs, T, mx):
    own = [tuple(x) for x in B.load()['owned']]; new = draft.pool({n for n, _ in own}); lw = target.liked(); t0 = time.time()

    def one(k):
        o = Core(own, new, T, [l], lw, tag='co%d' % k, mix=(.3, .5, .7)[k]); o.maxneed = mx; ix = {x: i for i, x in enumerate(o.owned)}; o.core = tuple(ix[tuple(x)] if tuple(x) in ix else next(i for i in range(o.nb) if o.owned[i][0] == x[0]) for x in core); o.rng.seed(time.time_ns() + k)
        return o, o.search(seeds=seeds(o, core, l) if k < 2 else [], wide=400, secs=secs, final=300)
    with ThreadPoolExecutor(3) as ex: V = list(ex.map(one, range(3)))
    o = V[0][0]; p, c = max(((p, c) for _, r in V for p, c in r), key=lambda x: x[0]); print('%s%d 第%d關 核心 %s：%.0f%%（%s）%s（%.0f 秒）' % (R.ROG[l].get('name'), l, T, '、'.join('%s[%s]' % x if x[1] else x[0] for x in core), 100 * p, '/'.join('%.0f' % (100 * r[0][0]) for _, r in V), target.show(o, c), time.time() - t0), flush=True)
    if p >= .2: pack(l, [o.owned[i] for i in c[0]], c[1])
    if p >= .1:
        with open(R.WORK / ('target.jsonl' if p >= .3 else 'core-found.jsonl'), 'a', encoding='utf-8') as f: f.write(json.dumps(dict(l=l, T=T, p=round(p, 3), sid=c[1], team=[list(o.owned[i]) for i in c[0]], need=[], path=[], t=time.strftime('%m-%d %H:%M')), ensure_ascii=False) + '\n')


if __name__ == '__main__':
    for l in map(int, sys.argv[1].split(',')):
        for c in sys.argv[2].split(';'): main(l, parse(c), float(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 318, int(sys.argv[5]) if len(sys.argv) > 5 else 9)
