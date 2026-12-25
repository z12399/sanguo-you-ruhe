"""對一批敵陣用現有持牌快搜，看大概多難；結果存 WORK/probe-<關>.json。用法：python probe.py <關數> <敵陣編號,…> <每組秒數> [標籤]"""
import json, sys, time
import rogsim as R, opt, brain as B, libd, draft
T, lids, secs = int(sys.argv[1]), [int(x) for x in sys.argv[2].split(',')], float(sys.argv[3]); tag = sys.argv[4] if len(sys.argv) > 4 else 'pb'; own = [tuple(x) for x in B.load()['owned']]; pos = {n: i for i, (n, _) in enumerate(own)}
G = []                                                       # 打第 300 系列的好隊當共同起點
for l in range(300, 311): G += [(tuple(pos[n] for n in r[0]), r[1], 0) for r in draft.own_rows(own, l, 3)]
f = R.WORK / ('probe-%d.json' % T); out = json.load(open(f, encoding='utf-8')) if f.exists() else {}
for l in lids:
    o = opt.Opt(own, T, [l], tag=tag); o.rng.seed(l); s = libd.seeds(o, l, 6) + G + [(tuple(pos[n] for n in t), sid, 0) for t, sid in draft.own_teams(own, l, 8)]
    r = o.search(seeds=[c for c in dict.fromkeys(s) if o.ok(c[0])], iters=99, wide=200, per0=8, secs=secs, final=200, quiet=True); p, c = r[0]
    print(time.strftime('%H:%M:%S'), l, R.ROG[l].get('name'), '%.0f%%' % (100 * p), o.text(c), flush=True)
    out[str(l)] = [[p, [list(o.owned[i]) for i in c[0]], c[1]] for p, c in r[:6]]
    if T == draft.FAR or l > 310:
        with open(R.WORK / 'draft-8.jsonl', 'a', encoding='utf-8') as g: g.write(json.dumps(dict(l=l, T=T, A=[], teams=[[[list(o.owned[i]) for i in c[0]], c[1], round(p, 3)] for p, c in r[:6]]), ensure_ascii=False) + '\n')
json.dump(out, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
