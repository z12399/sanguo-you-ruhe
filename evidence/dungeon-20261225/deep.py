"""比較搜尋深度：拿第 75／110 關中等難度的持牌樣本，加長搜尋看勝率能提高多少。
用法：python deep.py <起> <幾個> <秒數> <標籤>"""
import json, sys, time, rogsim as R, opt
rows = [json.loads(l) for l in open(R.WORK / 'rp2.jsonl', encoding='utf-8')]
rows = [r for r in rows if .25 <= r['p'] <= .85]; a, k, secs, tag = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
import rp2, random, rp
for r in rows[a:a + k]:
    ent = [tuple(x) for x in r['ent']] if 'ent' in r else None
    if ent is None:                      # 舊樣本沒存銘文候選：用固定種子重抽同類銘文
        rng = random.Random(len(r['own']) * 31 + r['l']); ent = []
        for n in r['own']:
            o3 = {x for x in (rng.choice(rp.TIER[rng.choice([5, 5, 6])]) for _ in range(3)) if x not in rp.C[R.CID[n]]}
            ent += [(n, R.INAME[x]) for x in o3] or [(n, '')]
    out = []
    for s in (13, secs):
        o = opt.Opt(ent, r['st'], [r['l']], tag='dp' + tag)
        q = o.search(iters=99, wide=260, per0=8, secs=s, final=600, quiet=True) if s == 13 else o.deep(secs=s); v = opt.Opt(ent, r['st'], [r['l']], tag='dq' + tag); p = v.recheck(q[0][1], 1500); out.append((p, o.fights, o.text(q[0][1])))
    print(r['st'], r['l'], R.ROG[r['l']].get('name'), '13秒 %.1f%%（%d 場） → %d秒 %.1f%%（%d 場）' % (100 * out[0][0], out[0][1], secs, 100 * out[1][0], out[1][1]), flush=True); print('    ', out[1][2], flush=True)
