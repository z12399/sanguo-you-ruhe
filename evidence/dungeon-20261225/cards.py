"""選卡：把目前持牌＋全部候選一起放進去，對後面關卡的每組敵陣找最佳隊，看哪些候選真的提高勝率。
用法：python cards.py <評估關數> "<候選卡名...>" [每組敵陣秒數] [新卡假設銘文]"""
import collections, json, subprocess, sys, time
import rogsim as R, opt, brain as B, libd


def part(T, options, secs, ins, p, k):
    d = B.load(); own = [tuple(x) for x in d['owned']]; have = {n for n, _ in own}
    new = [(n, i) for n in options if n not in have for i in dict.fromkeys(['', ins]) if not i or R.IID[i] not in B.C[R.CID[n]]]
    for l in R.level_ids(T)[p::k]:
        o = opt.Opt(own + new, T, [l], tag='cd%d_%d' % (T, p))
        seeds = []
        pos = {x: q for q, x in enumerate(o.owned)}
        for e in d['log'][::-1][:40]:
            if 'deck' in e: seeds.append((tuple(pos[tuple(x)] for x in own if x[0] in e['deck']), e['sid'], 0))
        seeds = [c for c in dict.fromkeys(libd.seeds(o, l) + seeds) if o.ok(c[0])]
        r = o.search(seeds=seeds[:16], iters=9, wide=280, per0=8, secs=secs, final=240, quiet=True)
        best = r[0][0]; w = {}
        good = [(q, c) for q, c in r]
        # 沒有某候選時的最佳：在已試過的隊伍裡找（場數夠的）
        ks = [(c, s) for c, s in o.stat.items() if len(c) == 3 and isinstance(c[0], tuple) and s[1] >= 40]
        for n in options:
            ex = [c for c, s in sorted(ks, key=lambda z: -(z[1][0] / z[1][1]))[:4000] if n not in [o.owned[i][0] for i in c[0]]][:5]
            o.eval(ex, 160, 21); w[n] = max((o.stat[(c, 21)][0] / o.stat[(c, 21)][1] for c in ex), default=0)
        used = collections.Counter(n for q, c in good if q >= best - .05 for n in {o.owned[i][0] for i in c[0]})
        print(json.dumps(dict(l=l, name=R.ROG[l].get('name'), best=best, wo=w, used=used, m=sum(q >= best - .05 for q, c in good), team=o.text(r[0][1])), ensure_ascii=False), flush=True)


if __name__ == '__main__':
    if sys.argv[1] == '-p':
        part(int(sys.argv[2]), sys.argv[3].split(), float(sys.argv[4]), sys.argv[5], int(sys.argv[6]), int(sys.argv[7])); raise SystemExit
    T, options = int(sys.argv[1]), sys.argv[2].split(); secs = sys.argv[3] if len(sys.argv) > 3 else '14'; ins = sys.argv[4] if len(sys.argv) > 4 else ('假死4' if T <= 20 else '假死5')
    t0 = time.time(); K = 4; busy = R.WORK / 'busy'; busy.write_text('cards')
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, '-p', str(T), ' '.join(options), secs, ins, str(p), str(K)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8') for p in range(K)]
    rows = []
    for p in ps:
        a, e = p.communicate(); rows += [json.loads(x) for x in a.splitlines() if x.startswith('{')]
        if p.returncode: print(e[-600:])
    busy.unlink(missing_ok=True); rows.sort(key=lambda r: r['l'])
    print('第 %d 關 %d 組敵陣，全部候選都有時平均 %.1f%%，%.0f 秒' % (T, len(rows), 100 * sum(r['best'] for r in rows) / len(rows), time.time() - t0))
    for n in sorted(options, key=lambda n: sum(r['wo'][n] - r['best'] for r in rows)):
        print('  %s 少了它 %+.1f%%｜進近最佳隊 %.0f%%｜受影響 %s' % (n, 100 * sum(min(0, r['wo'][n] - r['best']) for r in rows) / len(rows), 100 * sum(r['used'].get(n, 0) / r['m'] for r in rows) / len(rows),
              ' '.join('%s%+.0f' % (r['name'], 100 * (r['wo'][n] - r['best'])) for r in rows if r['wo'][n] - r['best'] < -.04)))
    for r in rows: print('   %d %s %.0f%% %s' % (r['l'], r['name'], 100 * r['best'], r['team']))
