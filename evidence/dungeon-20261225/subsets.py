"""放開找到的解法（free.jsonl）和計畫衝突的銘文，哪些其實不需要？把衝突的每一種「換回計畫版本」的組合都打一次，列出最划算的。
用法：SG_CORES=little python subsets.py <敵陣,…> [每種每關幾場，預設 50]"""
import itertools, json, sys, time
import rogsim as R, draft, plan, plansearch, polish, assign

L = [int(x) for x in sys.argv[1].split(',')]; q = int(sys.argv[2]) if len(sys.argv) > 2 else 50; s = plansearch.load(); dep = s.deps() if not s.dep else s.dep; m = assign.Meter()
for l in L:
    t0 = time.time(); w = s.full(l); hurt = {n: sum(v for k, v in d.items() if k % plan.H != l) for n, d in dep.items()}; F = sorted((x for x in map(json.loads, open(R.WORK / 'free.jsonl', encoding='utf-8')) if x[0] == l and x[1] >= .4 and all(n in s.a for n, _ in x[2])), key=lambda x: -x[1])[:3]; b = s.p[l][0][0]
    print('== %s 計畫 %.0f%%（值 %.2f 次）' % (plan.name(l), 100 * b, w * draft.use(b)), flush=True)
    for x in F:
        t = [tuple(y) for y in x[2]]; C = [i for i, (n, o) in enumerate(t) if o != s.a[n]]; T = [(l, tuple((n, s.a[n]) if i in S else (n, o) for i, (n, o) in enumerate(t)), x[3]) for k in range(len(C) + 1) for S in itertools.combinations(C, k)]; p = m(T, q); pen = lambda y: sum(hurt.get(n, 0) + plan.LI for n, o in y if o != s.a[n])
        print('解法 %.0f%% 兵法%d：%s｜衝突 %s' % (100 * x[1], x[3], '、'.join('%s[%s]' % y for y in t), ' '.join('%s[%s→%s] 代價%.1f' % (t[i][0], t[i][1], s.a[t[i][0]], hurt.get(t[i][0], 0)) for i in C)))
        for r, y in sorted(zip(p, T), key=lambda z: w * draft.use(z[0]) + pen(z[1][1]))[:4]: print('   %.0f%% 代價 %.1f 淨省 %.2f｜保留 %s' % (100 * r, pen(y[1]), w * (draft.use(b) - draft.use(r)) - pen(y[1]), ' '.join('%s[%s]' % (n, o) for n, o in y[1] if o != s.a[n]) or '（都換回）'))
        one = {i: p[T.index((l, tuple((n, s.a[n]) if j == i else (n, o) for j, (n, o) in enumerate(t)), x[3]))] for i in C}; print('   單獨換回：', ' '.join('%s→%.0f%%' % (t[i][0], 100 * v) for i, v in one.items()), '｜%.0f 秒' % (time.time() - t0), flush=True)
