"""規劃關數改了以後，替每組敵陣重新放開爬坡（任何卡、任何銘文、任何兵法）：起點直接用 assign.py 量過的隊（新關數的勝率）裡最好的幾支，彼此至少差三張卡。
結果附加到 free.jsonl（格式同 freeclimb.py），給 assign.py 和 perturb.py 用。用法：SG_CORES=big python refree.py <敵陣,敵陣…；省略＝照花費從多到少> [每組幾個起點，預設 2]"""
import json, sys, time
import rogsim as R, brain as B, draft, target, polish, plan, plansearch, climb, assign, freeclimb

say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)


def tops(l, k, s):
    """量過的隊裡這組最好的 k 支。鍵＝敵陣|兵法|卡[銘文]、…"""
    C = json.load(open(assign.CF, encoding='utf-8')); X = []
    for q, (p, n) in C.items():
        a, sid, t = q.split('|')
        if int(a) == l and n >= 160: X.append((p, tuple(tuple(y[:-1].split('[')) for y in t.split('、')), int(sid)))
    for x in map(json.loads, open(R.WORK / 'plan-found.jsonl', encoding='utf-8')):
        if x[0] % plan.H == l: X.append((0, tuple((n, x[4].get(n, s.a.get(n, ''))) for n in x[2]), x[3]))
    X = [x for x in X if all(n in s.a for n, _ in x[1]) and sum(R.cost([polish.enc(y)]) for y in x[1]) <= R.cap(plan.TP)]; X = sorted(X, key=lambda x: -x[0])[:60] + [x for x in X if not x[0]][-60:]; U = list(dict.fromkeys(x[1:] for x in X)); z = polish.rate(U, l, 240, 91); out = []
    for (p, _), x in sorted(zip(z, U), key=lambda y: -(y[0][0] + .02 * y[0][1])):
        if all(len({n for n, _ in x[0]} - {n for n, _ in y[0]}) >= 3 for y in out): out.append(x)
        if len(out) >= k: break
    return out


if __name__ == '__main__':
    s = plansearch.load(); A = dict(s.a); ops = {n: [op for op in target.OPS if R.IID[op] not in B.C[R.CID[n]]] for n in A}; o = s.cur()
    L = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 and sys.argv[1] != 'all' else sorted((l for l in s.wt if l < plan.H and l in o and o[l][0] < .95), key=lambda l: -s.full(l) * draft.use(o[l][0])); K = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    say('順序', ' '.join('%s%.0f' % (plan.name(l), 100 * o[l][0]) for l in L)); got = {}
    for k in range(K):
        for l in L:
            if got.get(l, 0) > .97: continue                # 已經有 97% 的解法就不用再找
            climb.idle(); t0 = time.time(); S = tops(l, k + 1, s)
            if len(S) <= k: continue
            t, sid = S[k]; p0 = polish.rate([(t, sid)], l, 600, 9)[0][0]; p, u, s2, n = polish.climb1(t, sid, l, A, ops); got[l] = max(p, got.get(l, 0)); say('%s 第%d支 %.0f%% → %.0f%%（%d 步，%.0f 秒；計畫裡 %.0f）兵法%d %s' % (plan.name(l), k + 1, 100 * p0, 100 * p, n, time.time() - t0, 100 * o[l][0], s2, '、'.join('%s[%s]%s' % (*x, '' if s.a[x[0]] == x[1] else '*') if x[1] else x[0] for x in u)))
            with open(freeclimb.OUT, 'a', encoding='utf-8') as f: f.write(json.dumps([l, round(p, 3), [list(x) for x in u], s2, [list(x) for x in t], sid, round(p0, 3)], ensure_ascii=False) + '\n')
