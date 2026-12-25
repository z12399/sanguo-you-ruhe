"""選卡：把目前持牌＋全部候選一起放進去，對後面關卡的每組敵陣找最佳隊，看哪些候選真的提高勝率。
用法：python cards.py <評估關數> "<候選卡名...>" [每組敵陣秒數] [新卡假設銘文]
每組敵陣：全部候選都可用時搜一次；進了好隊的候選，再各自「拿掉它」補搜一次；最後全部陣容用同一組種子重打，
所以沒用到的候選損失剛好是 0，不會混進搜尋運氣。結果存 WORK/cards-<關>.json（含每隊用到哪些候選，可直接算任兩張的組合）。"""
import collections, json, os, subprocess, sys, time
import rogsim as R, opt, brain as B, libd


def part(T, options, secs, ins, p, k):
    d = B.load(); own = [tuple(x) for x in d['owned']]; have = {n for n, _ in own}
    new = [(n, i) for n in options if n not in have for i in dict.fromkeys(['', ins]) if not i or R.IID[i] not in B.C[R.CID[n]]]
    for l in [l for l in R.level_ids(T) if not os.environ.get('ONLY200') or l < 300][p::k]:      # ONLY200：只看 200 系列
        tag = 'cd%d_%d' % (T, p); o = opt.Opt(own + new, T, [l], tag=tag); nm = lambda o, c: (tuple(o.owned[i] for i in c[0]), c[1])
        pos = {x: q for q, x in enumerate(o.owned)}; seeds = libd.seeds(o, l, 20)
        for e in d['log'][::-1][:40]:
            if 'deck' in e: seeds.append((tuple(pos[tuple(x)] for x in own if x[0] in e['deck']), e['sid'], 0))
        o.search(seeds=[c for c in dict.fromkeys(seeds) if o.ok(c[0])][:20], iters=30, wide=280, per0=8, secs=secs, final=160, quiet=True)
        need = lambda x: {n for n, _ in x[0]} - have
        # 有打夠場數的陣容；每個候選都要有幾隊不含它
        ks = sorted((c for c, s in o.stat.items() if len(c) == 3 and isinstance(c[0], tuple) and s[1] >= 40), key=lambda c: -o.score(c))[:3000]; ks = [nm(o, c) for c in ks]
        P = ks[:24]; hot = [n for n in options if any(n in need(x) for x in ks[:6])]
        for n in options: P += [x for x in ks if n not in need(x)][:6]
        P += [x for x in ks if not need(x)][:6]
        for n in hot:                                              # 進好隊的候選：拿掉它再搜
            o2 = opt.Opt(own + [z for z in new if z[0] != n], T, [l], tag=tag); q = {x: i for i, x in enumerate(o2.owned)}
            sd = [(tuple(q[z] for z in x[0]), x[1], 0) for x in ks if n not in need(x)][:16]
            o2.search(seeds=sd, iters=30, wide=160, per0=8, secs=secs * .45, final=160, quiet=True); P += [nm(o2, c) for c in o2.top(8)]
        P = list(dict.fromkeys(P)); v = R.run([(R.deck(x[0]), x[1], 0, T, l) for x in P], 100, seed0=81, tag=tag); rate = {x: z['win'] / z['n'] for x, z in zip(P, v)}
        keep = set(sorted(P, key=lambda x: -rate[x])[:16])
        for n in options: keep |= set(sorted((x for x in P if n not in need(x)), key=lambda x: -rate[x])[:4])
        for s in {frozenset(need(x)) for x in P}: keep |= set(sorted((x for x in P if need(x) <= s), key=lambda x: -rate[x])[:2])
        P = sorted(keep); v = R.run([(R.deck(x[0]), x[1], 0, T, l) for x in P], 500, seed0=82, tag=tag); rate = {x: z['win'] / z['n'] for x, z in zip(P, v)}
        b = max(P, key=lambda x: rate[x]); best = rate[b]; good = [x for x in P if rate[x] >= best - .05]
        w = {n: max((rate[x] for x in P if n not in need(x)), default=0) for n in options}; used = collections.Counter(n for x in good for n in need(x))
        print(json.dumps(dict(l=l, name=R.ROG[l].get('name'), best=best, wo=w, used=used, m=len(good), pool=[[sorted(need(x)), rate[x]] for x in P],
                              team='兵法%d 統%d %s' % (b[1], R.cost(R.deck(b[0])), R.show(R.deck(b[0])))), ensure_ascii=False), flush=True)


def pair_value(rows, pr):
    """這兩張（或一張）到手後，各敵陣最佳勝率的平均。"""
    return sum(max((p for need, p in r['pool'] if set(need) <= set(pr)), default=0) for r in rows) / len(rows)


if __name__ == '__main__':
    if sys.argv[1] == '-p':
        part(int(sys.argv[2]), sys.argv[3].split(), float(sys.argv[4]), sys.argv[5], int(sys.argv[6]), int(sys.argv[7])); raise SystemExit
    import itertools
    T, options = int(sys.argv[1]), sys.argv[2].split(); secs = sys.argv[3] if len(sys.argv) > 3 else '14'; ins = sys.argv[4] if len(sys.argv) > 4 else ('假死4' if T <= 20 else '假死5')
    t0 = time.time(); K = 4; busy = R.WORK / 'busy'; busy.write_text('cards')
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, '-p', str(T), ' '.join(options), secs, ins, str(p), str(K)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8') for p in range(K)]
    rows = []
    for p in ps:
        a, e = p.communicate(); rows += [json.loads(x) for x in a.splitlines() if x.startswith('{')]
        if p.returncode: print(e[-600:])
    busy.unlink(missing_ok=True); rows.sort(key=lambda r: r['l'])
    json.dump(rows, open(R.WORK / ('cards-%d.json' % T), 'w', encoding='utf-8'), ensure_ascii=False)
    print('第 %d 關 %d 組敵陣，全部候選都有時平均 %.1f%%，都不拿 %.1f%%，%.0f 秒' % (T, len(rows), 100 * sum(r['best'] for r in rows) / len(rows), 100 * pair_value(rows, ()), time.time() - t0))
    for n in sorted(options, key=lambda n: sum(r['wo'][n] - r['best'] for r in rows)):
        print('  %s 少了它 %+.1f%%｜只拿它 %.1f%%｜進近最佳隊 %.0f%%｜受影響 %s' % (n, 100 * sum(r['wo'][n] - r['best'] for r in rows) / len(rows), 100 * pair_value(rows, (n,)), 100 * sum(r['used'].get(n, 0) / r['m'] for r in rows) / len(rows),
              ' '.join('%s%+.0f' % (r['name'], 100 * (r['wo'][n] - r['best'])) for r in rows if r['wo'][n] - r['best'] < -.04)))
    print('  兩張：', '、'.join('%s+%s %.1f%%' % (*x, 100 * pair_value(rows, x)) for x in sorted(itertools.combinations(options, 2), key=lambda x: -pair_value(rows, x))[:8]))
    for r in rows: print('   %d %s %.0f%% %s' % (r['l'], r['name'], 100 * r['best'], r['team']))
