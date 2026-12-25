"""模擬「照規則發牌」的持牌，再對隨機敵陣找最佳陣容：量每張卡被用上的比率與可期待勝率。
用法：python rp.py <關數> <標籤> <秒數> [權重檔]   結果附加到 WORK/rp.jsonl"""
import json, math, random, sys, time
import rogsim as R, opt

st, tag, secs = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
WF = R.WORK / 'cardw.json'
W = json.load(open(WF, encoding='utf-8')) if WF.exists() else {}
C = R.conflicts()
TIER = {t: [i for i, r in R.INS.items() if r == t and i in R.INAME] for t in (4, 5, 6)}


def poolof(s): return 0 if s < 20 else 1 if s < 50 else 2 if s < 100 else 3


def collection(rng, stage):
    own = []
    w = lambda i: W.get(R.NAME[i], 0.2) * math.exp(rng.gauss(0, .5))      # 帶雜訊，讓各種牌都有機會被試到
    own += sorted(rng.sample(R.POOL[0], 20), key=w, reverse=True)[:8]
    for s in range(5, stage, 5):
        k, m = (8, 2) if s < 100 else (5, 1)
        offer = [i for i in rng.sample(R.POOL[poolof(s)], k) if i not in own]
        own += sorted(offer, key=w, reverse=True)[:m]
    tiers = [5] if stage <= 55 else [5, 5, 6]
    out = []
    for i in own:
        opts = set()
        for _ in range(4 if stage <= 55 else 5):
            x = rng.choice(TIER[rng.choice(tiers)] if stage > 25 else TIER[4])
            if x not in C[i]: opts.add(x)
        out += [(i, x) for x in (opts or {0})]
    return own, out


if __name__ == '__main__':
    rng = random.Random(hash((st, tag)) & 0xffffffff if False else sum(map(ord, tag)) * 7919 + st)
    t0 = time.time(); lids = R.level_ids(st)
    while time.time() - t0 < secs:
        own, ent = collection(rng, st)
        l = rng.choice(lids)
        o = opt.Opt(ent, st, [l], tag='rp' + tag)
        r = o.search(iters=6, wide=260, per0=8, secs=14, final=200, quiet=True)
        p, c = r[0]
        near = [x for q, x in r if q >= p - .05]
        used = {R.NAME[o.enc[i][0]] for i in c[0]}
        with open(R.WORK / 'rp.jsonl', 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(dict(st=st, l=l, p=p, own=[R.NAME[i] for i in own], used=sorted(used), sid=c[1],
                                     deck=[[R.NAME[o.enc[i][0]], R.INAME.get(o.enc[i][2], '')] for i in c[0]]), ensure_ascii=False) + '\n')
