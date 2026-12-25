"""以目前持牌為底，隨機補 14 張池 2 的卡（各配一個隨機五／六階銘文）當作「之後會拿到的卡」，
對後段敵陣找最佳隊，統計哪些卡真的會被用上。用法：python condlate.py run <片> <秒數上限> | stat"""
import collections, json, random, sys, time, glob
import rogsim as R, opt, brain as B, libd

INSC = ['神速', '还魂', '冥阵', '豪气', '重生5', '假死5', '多重5', '缓速', '天罡', '花魂', '城主', '幻化!', '贪狼!', '悟法!', '七杀!', '神农!']
C = R.conflicts()

if sys.argv[1] == 'run':
    part, limit = int(sys.argv[2]), float(sys.argv[3]); rng = random.Random(time.time_ns() + part); t0 = time.time(); f = open(R.WORK / ('clt-%d.jsonl' % part), 'a', encoding='utf-8')
    while time.time() - t0 < limit:
        own = [tuple(x) for x in B.load()['owned']]; have = {n for n, _ in own}
        weak = [l for l in R.level_ids(95) if (libd.rows(l) or [[0, 0, 0, 0]])[0][2] < .975]
        T, l = (95, rng.choice(weak)) if rng.random() < .3 else (122, rng.choice([x for x in R.level_ids(122) if x >= 300]))
        p2, p3 = (sorted(i for i in R.POOL[p] if R.NAME[i] not in have) for p in (2, 3))
        new = rng.sample(p2, 14) if T == 95 else rng.sample(p2, 20); new += [] if T == 95 else rng.sample([i for i in p3 if i not in R.POOL[2]] * 2 + [i for i in p3 if i not in new], 3)      # 第 120 關時大約多這麼多張
        ext = [(R.NAME[i], rng.choice([n for n in INSC if R.IID[n] not in C[i]])) for i in dict.fromkeys(new)]
        o = opt.Opt(own + ext, T, [l], tag='clt%d' % part); o.rng.seed(time.time_ns())
        r = o.search(seeds=libd.seeds(o, l, 10), iters=99, wide=260, per0=8, secs=16 if T == 95 else 26, final=200, quiet=True); p = r[0][0]
        near = [x for q, x in r if q >= p - .06]; use = collections.Counter(o.owned[i][0] for c in near for i in c[0])
        f.write(json.dumps(dict(T=T, l=l, p=p, ext=ext, use={k: v / len(near) for k, v in use.items()}, team=o.text(r[0][1])), ensure_ascii=False) + '\n'); f.flush()
else:
    S = [json.loads(x) for g in glob.glob(str(R.WORK / 'clt-*.jsonl')) for x in open(g, encoding='utf-8')]
    print(len(S), '組樣本；平均勝率', ' '.join('%s@%d %.0f%%(%d)' % (R.ROG[l].get('name'), T, 100 * sum(v) / len(v), len(v)) for (T, l), v in sorted(((k, [s['p'] for s in S if (s['T'], s['l']) == k]) for k in {(s['T'], s['l']) for s in S}), key=lambda z: sum(z[1]) / len(z[1]))))
    a, n, ins = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    for s in S:
        w = .3 + s['p']                                     # 打得贏的隊比較有參考價值
        for c, i in s['ext']: n[c] += w; a[c] += w * s['use'].get(c, 0); ins[c].append((s['use'].get(c, 0), i))
    val = {c: (a[c] + .15 * .8) / (n[c] + .8) for c in n}
    print('新卡：', ' '.join('%s%.0f' % (c, 100 * val[c]) for c in sorted(val, key=lambda c: -val[c])))
    o = collections.Counter(); m = 0
    for s in S:
        m += .3 + s['p']
        for c, v in s['use'].items():
            if c not in dict(s['ext']): o[c] += (.3 + s['p']) * v
    print('手上的：', ' '.join('%s%.0f' % (c, 100 * v / m) for c, v in o.most_common()))
    json.dump(val, open(R.WORK / 'condlate.json', 'w', encoding='utf-8'), ensure_ascii=False)
