"""比較搜尋設定（同樣場數）：python tune2.py <第幾份> <份數> <每次場數上限>。結果逐行附加到 WORK/tune2.jsonl"""
import json, random, sys, time, rogsim as R, opt, rp
rows = [r for r in (json.loads(l) for l in open(R.WORK / 'rp2.jsonl', encoding='utf-8')) if .2 <= r['p'] <= .85 and r['st'] in (75, 110)]
a, k, maxf = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
MODES = {'base': (0, 0.), 'div2': (2, 0.), 'dbl': (0, .3), 'div2dbl': (2, .3)}
for q, r in list(enumerate(rows))[a::k]:
    rng = random.Random(len(r['own']) * 31 + r['l'] + q); ent = []
    for n in r['own']:
        o3 = {x for x in (rng.choice(rp.TIER[rng.choice([5, 5, 6])]) for _ in range(2)) if x not in rp.C[R.CID[n]]}
        ent += [(n, R.INAME[x]) for x in o3] or [(n, '')]
    out = {}
    for m, (d, b) in MODES.items():
        o = opt.Opt(ent, r['st'], [r['l']], tag='t2%d' % a); o.div, o.double = d, b; o.rng = random.Random(q)
        x = o.search(iters=99, wide=260, per0=8, secs=999, final=400, quiet=True, maxf=maxf)
        v = opt.Opt(ent, r['st'], [r['l']], tag='t3%d' % a); out[m] = round(v.recheck(x[0][1], 1200), 4)
    open(R.WORK / 'tune2.jsonl', 'a', encoding='utf-8').write(json.dumps(dict(st=r['st'], l=r['l'], **out)) + '\n')
