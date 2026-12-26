"""打磨：把全局計畫裡每組敵陣的最好幾隊，用「單步改動全部試過」的方式往上爬。plan.py／plansearch.py 是隨機抽樣，單一但關鍵的改動（2026-12-26 孟達隊的朱然[玄武!]）抽中的機率只有幾千分之一，容易漏掉。
單步改動＝換位置、插隊、換卡（用計畫配置的銘文）、多帶或少帶一張、換兵法；開銘文時再加「任何卡換任何會出現的銘文」。前幾名互相組合，再用新種子複驗，進步超過誤差才收，直到沒有進步。
看 plan.TPS 兩關的平均。結果寫進 WORK/plan-found.jsonl，由 plan.py 拿全部敵陣驗算後決定收不收。
用法：SG_CORES=little SG_BG=1 python polish.py <總秒數> [敵陣,敵陣；省略＝全部，從最花次數的開始] [ins＝開銘文，省略＝先不開、下一輪再開]"""
import collections, itertools, json, sys, time
import rogsim as R, brain as B, draft, target, climb, plan, plansearch

TT = plan.TPS; ENC = {}


def enc(x):
    if x not in ENC: ENC[x] = R.deck([x])[0]
    return ENC[x]


def rate(X, l, q, sd):
    """X＝[(((卡, 銘文), …), 兵法)] → [(兩關平均勝率, 平均剩牌差)]。"""
    z = R.run([(tuple(enc(y) for y in t), s, 0, T, l) for T in TT for t, s in X], max(1, q // len(TT)), seed0=sd, tag='pl'); m = len(X); k = len(TT)
    return [(plan.eff([z[i + m * j]['win'] / z[i + m * j]['n'] for j in range(k)]), sum(z[i + m * j]['left_down'] - z[i + m * j]['left_up'] for j in range(k)) / k) for i in range(m)]


def near(t, sid, A, ops):
    """所有單步改動：{(隊, 兵法): (格, 換成什麼)}；換位置、插隊的格是 None。ops＝{卡: [可換的銘文]}。"""
    out = {}; n = len(t); cur = {x[0] for x in t}; put = lambda u, s, w: out.setdefault((tuple(u), s), w)
    for i in range(n):
        for j in range(n):
            if i != j: u = list(t); x = u.pop(i); u.insert(j, x); put(u, sid, (None, None))
            if j > i: u = list(t); u[i], u[j] = u[j], u[i]; put(u, sid, (None, None))
        if n > 5: put(t[:i] + t[i + 1:], sid, (None, None))
        for c, op in A.items():
            if c not in cur: put(t[:i] + ((c, op),) + t[i + 1:], sid, (i, (c, op)))
        for op in ops.get(t[i][0], ()): put(t[:i] + ((t[i][0], op),) + t[i + 1:], sid, (i, (t[i][0], op)))
    if n < 8:
        for c, op in A.items():
            if c not in cur:
                for j in range(n + 1): put(t[:j] + ((c, op),) + t[j:], sid, (None, None))
    for s in range(1, 17):
        if s != sid: put(t, s, ('s', s))
    out.pop((t, sid), None); return out


def climb1(t, sid, l, A, ops, say=None, top=1600):
    """從一隊往上爬到沒有進步。回傳 (勝率, 隊, 兵法, 走了幾步)。"""
    step = 0; sd = int(time.time()) % 90000; p0 = rate([(t, sid)], l, 1200, sd)[0][0]; cap = R.cap(plan.TP)
    while p0 < .985:
        climb.idle(); N = {k: w for k, w in near(t, sid, A, ops).items() if sum(R.cost([enc(y)]) for y in k[0]) <= cap}; X = list(N); sd += 7
        z = rate(X, l, 12, sd); X = [x for x, _ in sorted(zip(X, z), key=lambda y: -(y[1][0] + .02 * y[1][1]))[:90]]
        z = rate(X, l, 120, sd + 1); o = sorted(zip(X, z), key=lambda y: -(y[1][0] + .005 * y[1][1])); X = [x for x, _ in o[:14]]
        for a, b in itertools.combinations([x for x, _ in o[:12]], 2):      # 前幾名動到不同格的兩兩組合
            (i, u), (j, v) = N[a], N[b]
            if i is None or j is None or i == j or (i != 's' and j != 's' and u[0] == v[0]): continue
            y, s = list(t), sid
            for q, w in ((i, u), (j, v)):
                if q == 's': s = w
                else: y[q] = w
            if len({x[0] for x in y}) == len(y) and sum(R.cost([enc(x)]) for x in y) <= cap: X.append((tuple(y), s))
        X = list(dict.fromkeys(X)); z = rate(X, l, 200, sd + 2); X = [(t, sid)] + [x for x, _ in sorted(zip(X, z), key=lambda y: -y[1][0])[:6]]; z = rate(X, l, 1200, sd + 3)
        k = max(range(1, len(X)), key=lambda i: z[i][0]) if len(X) > 1 else 0
        if not k or z[k][0] < z[0][0] + .012: break
        p2 = rate([(t, sid), X[k]], l, 1600, sd + 4)            # 用新種子複驗，避免挑到運氣好的
        if p2[1][0] < p2[0][0] + .006: break
        (t, sid), p0 = X[k], p2[1][0]; step += 1
        if say: say('    第%d步 %.0f%% 兵法%d %s' % (step, 100 * p0, sid, '、'.join('%s[%s]' % x if x[1] else x[0] for x in t)))
    return p0, t, sid, step


def main(limit, ids, ins):
    t0 = time.time(); seen = plan.seen0('polish-ins' if ins else 'polish'); say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True); it = 0
    while time.time() - t0 < limit:
        climb.idle(); s = plansearch.load(); L = [l for l in (ids or s.wt) if s.p.get(l) and l in s.wt and s.p[l][0][0] < .97]
        if ids and all(seen[l] >= 1 for l in L): break
        mode = ins or (not ids and min((seen[l] for l in L), default=0) >= 1)      # 全部走過一輪不換銘文的，之後開銘文
        l = max(L, key=lambda l: (s.wt[l] * min(1.1, draft.use(s.p[l][0][0])) + .02) / (1 + seen[l]) ** 2.5); seen[l] += 1; plan.seen1('polish-ins' if ins else 'polish', seen); b = s.p[l][0][0]; it += 1; t1 = time.time(); lk = s.lock(l)
        ops = {n: [op for op in target.OPS if op != s.a.get(n) and R.IID[op] not in B.C[R.CID[n]]] for n in s.a if n not in lk} if mode else {}; A = dict(s.a)
        starts = list(dict.fromkeys([(tuple(s.p[l][0][1]), s.p[l][0][2])] + [(tuple(t), sid) for t, sid in s.sh[l]])); z = rate([(tuple((n, s.a[n]) for n in t), sid) for t, sid in starts], l, 400, 5); starts = [x for x, _ in sorted(zip(starts, z), key=lambda y: -y[1][0])]; pick = [starts[0]] + [x for x in starts[1:] if len(set(x[0]) & set(starts[0][0])) <= 5][:1]
        for t, sid in pick:
            p, u, s2, k = climb1(tuple((n, s.a[n]) for n in t), sid, l, A, ops); ch = {n: i for n, i in u if i != s.a.get(n, '')}
            say('%s %.0f%% → %.0f%%（%d 步，換銘文 %d，%.0f 秒）兵法%d %s' % (plan.name(l), 100 * b, 100 * p, k, len(ch), time.time() - t1, s2, '、'.join(n + ('[%s]' % i if n in ch else '') for n, i in u))); t1 = time.time()
            if p > b + .015:
                with open(R.WORK / 'plan-found.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps([l, round(p, 3), [n for n, _ in u], s2, ch], ensure_ascii=False) + '\n')


if __name__ == '__main__': main(float(sys.argv[1]), [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] != '-' else None, 'ins' in sys.argv[3:])
