"""先硬收、再修補：把某組難敵陣的完整解法（整套銘文）強制放進計畫，讓被搶走銘文的其他敵陣重新找隊，全部修完再和原計畫比總次數。
plan.py 一次只收「當下就划算」的改動，賀齊、張寧、孟達的解法要同時換三四張主力的銘文，當下一定變差，永遠收不進去（2026-12-26）。
比較划算才寫進 plan.json，plan.py 會自動接手。用法：SG_CORES=big SG_BG=1 python perturb.py <敵陣> [用 free.jsonl 裡第幾好的解法，預設 0] [修補幾輪，預設 2]"""
import itertools, json, shutil, sys, time
import rogsim as R, brain as B, draft, plan, plansearch, polish, climb, softclimb

say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)


def adopt(l0):
    """把 perturb-<敵陣>.json 存下的整套配法和「最新的計畫」用同樣場數、同樣種子比一次，比較省就寫進 plan.json。主計畫這段時間可能也變了，所以比兩種收法：只加上這次改的／整套照這邊的。
    每換一種配置都要先把兩邊的隊全部放回去再篩：refresh 只留目前配置下的前 18 隊，2026-12-26 21:33 就因為先用舊配置篩過，把新配法的好隊刪光，5.9 次比成 9.4 次。"""
    z = json.load(open(R.WORK / ('perturb-%d.json' % l0), encoding='utf-8')); n = plansearch.load(); n.J0 = 0; a1 = dict(n.a); own = {l: list(v) for l, v in n.sh.items()}; mine = [(int(l), (tuple(t), sid)) for l, v in z['teams'].items() for t, sid, _ in v]

    def J(a, q=(40, 500)):
        n.a = dict(a)
        for l in own: n.sh[l] = {x: 0. for x in own[l]}
        for l, x in mine:
            if all(c in n.a for c in x[0]): n.sh[l][x] = 0.
        n.refresh(q); return n.J(n.cur(), n.a)
    b1 = J(a1); V = [(J(a), a) for a in ({**a1, **{c: i for c, i in z['a'].items() if i != z['a0'].get(c, '')}}, {**a1, **z['a']})]; j1, a = min(V, key=lambda x: x[0]); say('最後比較：最新計畫 %.2f → 只加上這次改的 %.2f／整套照這邊的 %.2f 次' % (b1, V[0][0], V[1][0]))
    if j1 >= b1 - .15: return
    J(a); shutil.copy(plan.F, plan.F.with_name('plan-before-perturb.json')); N = n.need(); bad = [x for x in N if x[0] == '銘' and x[3] < plan.LI]
    for x in bad: n.a[x[2]] = n.now.get(x[2], '')
    n.J0 = json.load(open(plan.F, encoding='utf-8')).get('J0', b1); n.refresh(); n.log.append('perturb %d %.1f→%.1f' % (l0, b1, j1)); n.save([x for x in N if x not in bad]); n.save(keep=n.keeps()); say('寫入 plan.json：%.2f 次，缺 %d 樣：' % (n.J(n.cur(), n.a), len(N) - len(bad)) + '、'.join('%s %.2f' % ('＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1]), x[3]) for x in N[:24] if x not in bad)); o = n.cur(); say('  最低的：' + ' '.join('%s %.0f' % (plan.name(l), 100 * o[l][0]) for l in sorted(o, key=lambda l: o[l][0])[:22]))


TRIED = R.WORK / 'perturb-tried.json'


def pick():
    """自動挑一個最值得硬收的解法：每組敵陣放開找到的隊（free.jsonl），先用 .6×deps 粗估「這組省的－別組多花的」，前 6 名再真的打一遍算代價；試過的不再試。"""
    s = plansearch.load(); s.J0 = 0; s.refresh(); s.deps(); o = s.cur(); tried = json.load(open(TRIED, encoding='utf-8')) if TRIED.exists() else []; X = []
    for x in map(json.loads, open(R.WORK / 'free.jsonl', encoding='utf-8')):
        l, t, sid = x[0], tuple(map(tuple, x[2])), x[3]; key = '%d|%d|%s' % (l, sid, '、'.join('%s[%s]' % y for y in t))
        if l in s.wt and l in o and key not in tried and all(n in s.a for n, _ in t) and x[1] > o[l][0] + .04: X.append((key, l, t, sid))
    best = {}
    for key, l, t, sid in X:
        hurt = {n: sum(v for e, v in d.items() if e % plan.H != l) for n, d in s.dep.items()}; C = [i for i, (n, i2) in enumerate(t) if i2 != s.a[n]]; Y = [tuple((n, s.a[n]) if i in S else (n, z) for i, (n, z) in enumerate(t)) for k in range(min(5, len(C))) for S in itertools.combinations(C, k)]
        z = [p for p, _ in polish.rate([(y, sid) for y in Y], l, 60, 77)]; g = lambda y, p, c: s.full(l) * (draft.use(o[l][0]) - draft.use(p)) - sum(c(n, i) + s.rare(n, i) for n, i in y if i != s.a[n]); y, p = max(zip(Y, z), key=lambda v: g(*v, lambda n, i: .6 * hurt.get(n, 0) + plan.LI)); best[key] = (g(y, p, lambda n, i: .6 * hurt.get(n, 0) + plan.LI), l, t, sid, y, p)
    R6 = sorted(best.items(), key=lambda v: -v[1][0])[:6]; out = []
    for key, (g0, l, t, sid, y, p) in R6: c = sum(s.price(n, i, l) + s.rare(n, i) for n, i in y if i != s.a[n]); g1 = s.full(l) * (draft.use(o[l][0]) - draft.use(p)); out.append((g1 - .5 * c, key, l, t, sid)); say('  候選 %s %.0f→%.0f%%：這組省 %.2f、別組多花 %.2f｜%s' % (plan.name(l), 100 * o[l][0], 100 * p, g1, c, ' '.join('%s[%s←%s]' % (n, i, s.a[n]) for n, i in y if i != s.a[n])))      # 修補通常能救回一半，所以代價打五折排序
    if not out or max(out)[0] < .25: say('沒有值得硬收的'); return None
    b = max(out); TRIED.write_text(json.dumps(tried + [b[1]], ensure_ascii=False), encoding='utf-8'); return b[2:]


def main(l0, kth, rounds, team=None):
    t0 = time.time(); s = plansearch.load(); s.J0 = 0; s.refresh(); s.deps(); a0 = dict(s.a); old = s.cur(); base = s.J(old, s.a); F = sorted((x for x in map(json.loads, open(R.WORK / 'free.jsonl', encoding='utf-8')) if x[0] == l0 and all(n in s.a for n, _ in x[2])), key=lambda x: -x[1])
    t, sid = team or ([tuple(x) for x in F[kth][2]], F[kth][3])
    fin = lambda n: s.a.get(n, '')
    hurt = {n: sum(v for q, v in d.items() if q % plan.H != l0) for n, d in s.dep.items()}; w = s.full(l0); X = [tuple((n, fin(n) if i in S else o) for i, (n, o) in enumerate(t)) for k in range(6) for S in itertools.combinations([i for i, (n, o) in enumerate(t) if o != fin(n)], k)]      # 這套解法裡哪些銘文值得搶：每一種「換回計畫版本」的組合都打，取「這組省的－別組多花的」最多的
    f = lambda x, p: w * draft.use(p) + sum(.6 * hurt.get(n, 0) + plan.LI + s.rare(n, o) for n, o in x if o != fin(n)); z = [x[0] for x in polish.rate([(x, sid) for x in X], l0, 60, 77)]; X = [x for x, _ in sorted(zip(X, z), key=lambda y: f(*y)) if any(o != fin(n) for n, o in x) and max(z) > 0 and _ > .5 * max(z)][:8]; z = [x[0] for x in polish.rate([(x, sid) for x in X], l0, 500, 78)]; px = {(n, o): s.price(n, o, l0) for x in X for n, o in x if o != fin(n)}; f = lambda x, p: w * draft.use(p) + sum(px[(n, o)] + s.rare(n, o) for n, o in x if o != fin(n)); t, p0 = min(zip(X, z), key=lambda y: f(*y)); p = [p0]
    ch = {n: o for n, o in t if o != fin(n)}; say('%s 的解法 %.0f%%，要改 %s｜原計畫 %.2f 次' % (plan.name(l0), 100 * p[0], ' '.join('%s[%s←%s]' % (n, o, fin(n)) for n, o in ch.items()), base))
    s.a = {**s.a, **ch}; s.add(l0, [n for n, _ in t], sid); s.refresh(); s.deps(); j = s.J(s.cur(), s.a); say('硬收之後 %.2f 次；' % j + ' '.join('%s %.0f→%.0f' % (plan.name(l), 100 * old[l][0], 100 * s.cur()[l][0]) for l in sorted(old, key=lambda l: s.cur()[l][0] - old[l][0]) if abs(s.cur()[l][0] - old[l][0]) > .03))
    s.hold = set(ch)                                        # 剛硬收的銘文鎖住，不然修補時又被換回去（2026-12-26 21:19 伏皇后隊就把卑彌呼換回假死5）
    for r in range(rounds):
        gain = 0; o = s.cur(); L = sorted((l for l in s.wt if l in o and o[l][0] < .97 and (r or s.wt[l] * (draft.use(o[l][0]) - draft.use(old[l][0])) > .02)), key=lambda l: -s.wt[l] * (draft.use(o[l][0]) - (.7 if r else 1) * draft.use(old[l][0])))[:16]
        for l in L:
            climb.idle(); hurt = {n: sum(v for q, v in d.items() if q % plan.H != l % plan.H) for n, d in s.deps().items()}; pen = lambda x: sum(hurt.get(n, 0) + plan.LI + s.rare(n, o) for n, o in x if o != s.a[n]); X = [x for x in softclimb.bank(s, l) if all(o == s.a[n] for n, o in x[0] if n in s.hold)]; z = polish.rate(X, l % plan.H, 24, 61); X = [x for x, _ in sorted(zip(X, z), key=lambda y: -(y[1][0] + .02 * y[1][1]))[:30]]; z = polish.rate(X, l % plan.H, 150, 62); X = [x for x, _ in sorted(zip(X, z), key=lambda y: s.full(l) * draft.use(y[1][0]) + min(.4, .1 * pen(y[0][0])))]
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
        if gain < .05 or j > base + 3.5: break
    json.dump(dict(a=s.a, a0=a0, teams={str(l): [[list(x[1]), x[2], round(x[0], 3)] for x in v[:5]] for l, v in s.p.items()}), open(R.WORK / ('perturb-%d.json' % l0), 'w', encoding='utf-8'), ensure_ascii=False); adopt(l0)
    say('共 %.0f 秒' % (time.time() - t0))


if __name__ == '__main__' and sys.argv[1] == 'auto':
    x = pick()
    if x: main(x[0], 0, 2, (list(x[1]), x[2]))
elif __name__ == '__main__': adopt(int(sys.argv[2])) if sys.argv[1] == 'adopt' else main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(sys.argv[3]) if len(sys.argv) > 3 else 2)
