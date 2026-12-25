"""比較搜尋設定：同樣秒數下，哪種設定找到的隊最強（用另一組種子 1200 場複驗）。
用法：python tune.py <樣本起點> <樣本數> <秒數> <標籤>"""
import json, random, sys, time, rogsim as R, opt, rp
rows = [r for r in (json.loads(l) for l in open(R.WORK / 'rp2.jsonl', encoding='utf-8')) if r['p'] <= .85 and r['st'] in (75, 110)]
a, k, secs, tag = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
MODES = {'現行 per8 寬260': lambda o: o.search(iters=99, wide=260, per0=8, secs=secs, final=400, quiet=True),
         'per4 寬500': lambda o: o.search(iters=99, wide=500, per0=4, secs=secs, final=400, quiet=True),
         'per16 寬130': lambda o: o.search(iters=99, wide=130, per0=16, secs=secs, final=400, quiet=True),
         '四島 deep': lambda o: o.deep(secs=secs, final=400)}
for r in rows[a:a + k]:
    rng = random.Random(len(r['own']) * 31 + r['l']); ent = []
    for n in r['own']:
        o3 = {x for x in (rng.choice(rp.TIER[rng.choice([5, 5, 6])]) for _ in range(2)) if x not in rp.C[R.CID[n]]}
        ent += [(n, R.INAME[x]) for x in o3] or [(n, '')]
    out = []
    for m, f in MODES.items():
        o = opt.Opt(ent, r['st'], [r['l']], tag='tu' + tag); q = f(o); v = opt.Opt(ent, r['st'], [r['l']], tag='tv' + tag); out.append('%s %.1f%%(%dk)' % (m, 100 * v.recheck(q[0][1], 1200), o.fights // 1000))
    print(r['st'], R.ROG[r['l']].get('name'), '｜', '  '.join(out), flush=True)
