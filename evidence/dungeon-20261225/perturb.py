"""先硬收、再修補：把某組難敵陣的完整解法（整套銘文）強制放進計畫，讓被搶走銘文的其他敵陣重新找隊，全部修完再和原計畫比總次數。
plan.py 一次只收「當下就划算」的改動，賀齊、張寧、孟達的解法要同時換三四張主力的銘文，當下一定變差，永遠收不進去（2026-12-26）。
比較划算才寫進 plan.json，plan.py 會自動接手。用法：SG_CORES=big SG_BG=1 python perturb.py <敵陣> [用 free.jsonl 裡第幾好的解法，預設 0] [修補幾輪，預設 2]"""
import itertools, json, shutil, sys, time
import rogsim as R, brain as B, draft, plan, plansearch, polish, climb, softclimb

say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)


def main(l0, kth, rounds):
    t0 = time.time(); s = plansearch.load(); s.J0 = 0; s.refresh(); s.deps(); a0 = dict(s.a); old = s.cur(); base = s.J(old, s.a); F = sorted((x for x in map(json.loads, open(R.WORK / 'free.jsonl', encoding='utf-8')) if x[0] == l0 and all(n in s.a for n, _ in x[2])), key=lambda x: -x[1])
    t, sid = [tuple(x) for x in F[kth][2]], F[kth][3]
    fin = lambda n: s.a.get(n, '')
    hurt = {n: sum(v for q, v in d.items() if q % plan.H != l0) for n, d in s.dep.items()}; w = s.full(l0); X = [tuple((n, fin(n) if i in S else o) for i, (n, o) in enumerate(t)) for k in range(6) for S in itertools.combinations([i for i, (n, o) in enumerate(t) if o != fin(n)], k)]      # 這套解法裡哪些銘文值得搶：每一種「換回計畫版本」的組合都打，取「這組省的－別組多花的」最多的
    f = lambda x, p: w * draft.use(p) + sum(.6 * hurt.get(n, 0) + plan.LI for n, o in x if o != fin(n)); z = [x[0] for x in polish.rate([(x, sid) for x in X], l0, 60, 77)]; X = [x for x, _ in sorted(zip(X, z), key=lambda y: f(*y)) if any(o != fin(n) for n, o in x) and max(z) > 0 and _ > .5 * max(z)][:8]; z = [x[0] for x in polish.rate([(x, sid) for x in X], l0, 500, 78)]; t, p0 = min(zip(X, z), key=lambda y: f(*y)); p = [p0]
    ch = {n: o for n, o in t if o != fin(n)}; say('%s 的解法 %.0f%%，要改 %s｜原計畫 %.2f 次' % (plan.name(l0), 100 * p[0], ' '.join('%s[%s←%s]' % (n, o, fin(n)) for n, o in ch.items()), base))
    s.a = {**s.a, **ch}; s.add(l0, [n for n, _ in t], sid); s.refresh(); s.deps(); j = s.J(s.cur(), s.a); say('硬收之後 %.2f 次；' % j + ' '.join('%s %.0f→%.0f' % (plan.name(l), 100 * old[l][0], 100 * s.cur()[l][0]) for l in sorted(old, key=lambda l: s.cur()[l][0] - old[l][0]) if abs(s.cur()[l][0] - old[l][0]) > .03))
    keep = set(ch)
    for r in range(rounds):
        gain = 0; o = s.cur(); L = sorted((l for l in s.wt if l in o and o[l][0] < .97 and (r or s.wt[l] * (draft.use(o[l][0]) - draft.use(old[l][0])) > .02)), key=lambda l: -s.wt[l] * (draft.use(o[l][0]) - (.7 if r else 1) * draft.use(old[l][0])))[:16]
        for l in L:
            climb.idle(); hurt = {n: sum(v for q, v in d.items() if q % plan.H != l % plan.H) for n, d in s.deps().items()}; pen = lambda x: sum(hurt.get(n, 0) + plan.LI for n, o in x if o != s.a[n]); X = softclimb.bank(s, l); z = polish.rate(X, l % plan.H, 24, 61); X = [x for x, _ in sorted(zip(X, z), key=lambda y: -(y[1][0] + .02 * y[1][1]))[:30]]; z = polish.rate(X, l % plan.H, 150, 62); X = [x for x, _ in sorted(zip(X, z), key=lambda y: s.full(l) * draft.use(y[1][0]) + min(.4, .1 * pen(y[0][0])))]
            st = X[:1] + [x for x in X[1:] if len({n for n, _ in x[0]} ^ {n for n, _ in X[0][0]}) >= 4][:1]; best = None      # 兩個不同的起點，扣分由輕到重
            for x in st[:1 + (r == 0)]:
                for p, u, sd, c in plan.soft(s, l, 0, None, starts=[x], lams=(.1, .3, 1.) if pen(x[0]) > .5 else (1.,)):
                    if p < s.cur()[l][0] + .02: continue
                    g, a, z = s.trial(c, [(l, u, sd)])
                    if g >= .03 and (best is None or g > best[0]): best = (g, a, z, c)
            if best is None: say('  %s %.0f%% 沒有更好的' % (plan.name(l), 100 * s.cur()[l][0])); continue
            g, a, z, c = best; g2, _ = s.confirm(a, z)
            if g2 > .02: b0 = s.p[l][0][0]; s.a = a; s.refresh(); s.deps(); gain += g2; say('  修 %s %.0f→%.0f，省 %.2f 次%s' % (plan.name(l), 100 * b0, 100 * s.p[l][0][0], g2, '｜換 ' + ' '.join('%s[%s]' % x for x in c.items()) if c else ''))
        j = s.J(s.cur(), s.a); say('第 %d 輪修補後 %.2f 次（原計畫 %.2f），%.0f 秒' % (r + 1, j, base, time.time() - t0))
        if gain < .05 or j > base + 2.5: break
    # 最後和「最新的計畫」用同樣場數、同樣種子比一次
    n = plansearch.load(); n.J0 = 0
    for l in s.sh:
        for (u, sd) in s.sh[l]: n.add(l, u, sd)
    n.refresh((40, 500)); b1 = n.J(n.cur(), n.a); a1 = dict(n.a); n.a = {**n.a, **{c: i for c, i in s.a.items() if i != a0.get(c, '')}}; n.refresh((40, 500)); j1 = n.J(n.cur(), n.a); say('最後比較：最新計畫 %.2f → 這一套 %.2f 次' % (b1, j1))
    if j1 < b1 - .15:
        shutil.copy(plan.F, plan.F.with_name('plan-before-perturb.json')); N = n.need(); bad = [x for x in N if x[0] == '銘' and x[3] < plan.LI]
        for x in bad: n.a[x[2]] = n.now.get(x[2], '')
        n.J0 = json.load(open(plan.F, encoding='utf-8')).get('J0', b1); n.refresh(); n.log.append('perturb %d %.1f→%.1f' % (l0, b1, j1)); n.save([x for x in N if x not in bad]); n.save(keep=n.keeps()); say('寫入 plan.json：%.2f 次，缺 %d 樣：' % (n.J(n.cur(), n.a), len(N) - len(bad)) + '、'.join('%s %.2f' % ('＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1]), x[3]) for x in N[:24] if x not in bad))
    else:                                                   # 隊伍本身的進步（不換銘文的）還是有用，留給 plan.py 判斷
        with open(R.WORK / 'plan-found.jsonl', 'a', encoding='utf-8') as f:
            for l, x in s.cur().items():
                c = {m: s.a[m] for m in x[1] if s.a[m] != a1.get(m, '')}
                if len(c) <= 1 and x[0] > n.p[l][0][0]: f.write(json.dumps([l, round(x[0], 3), list(x[1]), x[2], c], ensure_ascii=False) + '\n')
    say('共 %.0f 秒' % (time.time() - t0))


if __name__ == '__main__': main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(sys.argv[3]) if len(sys.argv) > 3 else 2)
