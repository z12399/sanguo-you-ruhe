"""第一段：讓每組敵陣各自放開（任何卡、任何會出現的銘文、任何兵法），從幾支不同的隊用「單步改動全試」爬到頂，得到每組敵陣的好隊清單；
第二段 assign.py 再決定每張卡到底裝哪個銘文。多個行程可以同時跑（用認領檔分工）。結果附加到 WORK/free.jsonl。
起點由 start() 從全部敵陣的好隊裡挑，和用過的不重複。用法：SG_CORES=big SG_BG=1 python freeclimb.py <敵陣,敵陣> [每組幾個起點，預設 3]"""
import json, os, sys, time
import rogsim as R, brain as B, draft, target, polish, plan, plansearch, climb

OUT = R.WORK / 'free.jsonl'


def bank(s):
    """所有敵陣目前知道的好隊（帶銘文）：爬坡結果、計畫的隊、目標隊。拿別組敵陣的好隊當起點，常常比自己的隊更有發展（2026-12-26 張寧隊就是從 14% 的起點爬到 98%）。"""
    X = {}; ok = lambda t: all(n in s.a and (not i or i in R.IID and R.IID[i] not in B.C[R.CID[n]]) for n, i in t) and len({n for n, _ in t}) == len(t); put = lambda t, sid: ok(t) and sum(R.cost([polish.enc(y)]) for y in t) <= R.cap(plan.TP) and X.setdefault((tuple(t), sid), 1)
    if OUT.exists():
        for x in open(OUT, encoding='utf-8'): x = json.loads(x); put([tuple(y) for y in x[2]], x[3])
    for l in s.p:
        for t, sid in [(x[1], x[2]) for x in s.p[l][:1]] + list(s.sh[l])[:12]: put([(n, s.a[n]) for n in t], sid)
    for f in ('target.jsonl', 'core-found.jsonl'):
        if (R.WORK / f).exists():
            for x in open(R.WORK / f, encoding='utf-8'): x = json.loads(x); put([tuple(y) for y in x['team']], x['sid'])
    return list(X)


def used(l):
    """這組敵陣已經從哪些隊開始爬過、爬到哪些隊。"""
    return [t for x in (json.loads(y) for y in open(OUT, encoding='utf-8')) if x[0] == l for t in ([tuple(z) for z in x[4]], [tuple(z) for z in x[2]])] if OUT.exists() else []


def start(s, l):
    """挑一個起點：全部好隊先各打 24 場、前 40 名再打 160 場，和已經用過的起點、已經爬到的隊至少差三張卡，取最好的；也看剩牌差（贏不了但打得久的隊有發展）。"""
    U = [{n for n, _ in t} for t in used(l)]; X = [x for x in bank(s) if all(len({n for n, _ in x[0]} - u) >= 3 for u in U)]
    if not X: return None
    z = polish.rate(X, l, 24, 5); X = [x for x, _ in sorted(zip(X, z), key=lambda y: -(y[1][0] + .03 * y[1][1]))[:40]]; z = polish.rate(X, l, 160, 6); return max(zip(X, z), key=lambda y: y[1][0] + .03 * y[1][1])[0]


if __name__ == '__main__':
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 3; say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True); s = plansearch.load(); A = dict(s.a); ops = {n: [op for op in target.OPS if R.IID[op] not in B.C[R.CID[n]]] for n in A}
    for k in range(K):
        for l in map(int, sys.argv[1].split(',')):
            c = R.WORK / ('fc-%d-%d.claim' % (l, k))
            try: open(c, 'x').close()
            except FileExistsError: continue
            climb.idle(); best = max((x[1] for x in map(json.loads, open(OUT, encoding='utf-8')) if x[0] == l), default=0) if OUT.exists() else 0; t0 = time.time(); x = start(s, l)
            if not x: continue
            t, sid = x; p0 = polish.rate([(t, sid)], l, 600, 9)[0][0]; p, u, s2, n = polish.climb1(t, sid, l, A, ops); say('%s 第%d次 %.0f%% → %.0f%%（%d 步，%.0f 秒；之前最好 %.0f）兵法%d %s' % (plan.name(l), k + 1, 100 * p0, 100 * p, n, time.time() - t0, 100 * best, s2, '、'.join('%s[%s]' % x if x[1] else x[0] for x in u)))
            with open(OUT, 'a', encoding='utf-8') as f: f.write(json.dumps([l, round(p, 3), [list(x) for x in u], s2, [list(x) for x in t], sid, round(p0, 3)], ensure_ascii=False) + '\n')
