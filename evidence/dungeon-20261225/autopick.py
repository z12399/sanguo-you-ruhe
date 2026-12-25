"""自動選卡：讀候選 → 兩個關段評估（cards.py）→ 最好的幾種兩張組合再對弱勢敵陣補搜（pairs.py）→ 選卡。
用法：python autopick.py [只算不選＝dry]"""
import itertools, json, subprocess, sys, time
import rogsim as R, brain as B
from cards import pair_value


def say(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)


def span(stage):
    """兩個評估關數：近的看眼前，遠的從第 86 關起固定看第 120 關以後那批難隊。"""
    return (max(68, stage + 20), max(84, stage + 40)) if stage <= 60 else (stage + 12, stage + 34) if stage <= 81 else (stage + 12, 126) if stage <= 106 else (stage + 14, stage + 30)


def evaluate(opts, stage, n=2, secs=12):
    """回傳 (選的卡, 單卡排名)。"""
    T = span(stage); py = [sys.executable, '-X', 'utf8']
    ps = [subprocess.Popen(py + ['cards.py', str(t), ' '.join(opts), str(secs)], stdout=open(R.WORK / ('cards-%d.txt' % t), 'w', encoding='utf-8')) for t in T]
    if any(p.wait() for p in ps): raise SystemExit('選卡評估失敗')
    J = [json.load(open(R.WORK / ('cards-%d.json' % t), encoding='utf-8')) for t in T]
    late = json.load(open(R.WORK / 'late.json', encoding='utf-8')); pre = lambda pr: (3 if stage <= 50 else 5 if stage <= 81 else 3 if stage <= 100 else 2) * sum(late.get(o, .1) for o in pr)
    V = {pr: sum(100 * pair_value(rows, pr) for rows in J) / 2 + pre(pr) for pr in itertools.combinations(opts, n)}
    rk = sorted(V, key=lambda p: -V[p]); base = [100 * pair_value(rows, ()) for rows in J]
    loss = {o: sum(100 * sum(r['best'] - r['wo'][o] for r in rows) / len(rows) for rows in J) / 2 for o in opts}
    say('  第 %d／%d 關：都不拿 %.1f／%.1f%%，全拿 %.1f／%.1f%%；少了它掉多少：' % (*T, *base, *(100 * sum(r['best'] for r in rows) / len(rows) for rows in J)), '、'.join('%s %.1f' % (o, loss[o]) for o in sorted(opts, key=lambda o: -loss[o])))
    f = lambda pr: '／'.join('%.1f' % (100 * pair_value(rows, pr)) for rows in J)
    say('  初步：', '、'.join('%s %s' % ('+'.join(p), f(p)) for p in rk[:6]))
    gain = sum(sum(r['best'] for r in rows) / len(rows) - pair_value(rows, ()) for rows in J) / 2
    few = sum(loss[o] >= .15 for o in opts) <= n and all(loss[o] < .15 or o in rk[0] for o in opts)      # 有用的不超過能拿的張數，而且都已在首選裡
    if n == 1 or V[rk[0]] - V[rk[1]] > 3 or gain < .006 or few: return list(rk[0]), rk      # 明顯領先，或全拿也幾乎沒差（改看長期價值）
    P = rk[:4]; weak = [r['l'] for r in sorted(J[1], key=lambda r: r['best']) if r['best'] < .97 and len({round(pair_value([r], p), 2) for p in rk[:8]}) > 1][:7]      # 只補搜會因選法不同而有差的敵陣
    if not weak: return list(rk[0]), rk
    subprocess.run(py + ['pairs.py', '%d:%s' % (T[1], ','.join(map(str, weak))), ' '.join('+'.join(p) for p in P), str(secs)], check=True, stdout=open(R.WORK / 'pairs.txt', 'w', encoding='utf-8'))
    q = {(r[2], r[1]): r[3] for r in json.load(open(R.WORK / 'pairs.json', encoding='utf-8'))}

    def final(p):                                        # 後段那一關：每組敵陣取兩次搜尋裡較好的
        s = sum(max(q.get(('+'.join(p), r['l']), 0), max((x for need, x in r['pool'] if set(need) <= set(p)), default=0)) for r in J[1]) / len(J[1])
        return 100 * pair_value(J[0], p), 100 * s
    F = {p: sum(final(p)) / 2 + pre(p) for p in P}; b = max(P, key=lambda p: F[p])
    say('  補搜：', '、'.join('%s %.1f／%.1f%%' % ('+'.join(p), *final(p)) for p in sorted(P, key=lambda p: -F[p]))); return list(b), rk


def single(opts, stage, secs=14):
    """第 100 關後 5 選 1：直接搜每張候選在眼前與後段的隊，再用 draft.py 的隊庫模擬之後幾次 5 選 1，選長期平均最高的。"""
    import draft
    T0 = stage + 12; py = [sys.executable, '-X', 'utf8']; ps = [subprocess.Popen(py + ['cards.py', str(t), ' '.join(opts), str(secs)], stdout=open(R.WORK / ('cards-%d.txt' % t), 'w', encoding='utf-8')) for t in sorted({T0, draft.FAR})]
    if any(p.wait() for p in ps): raise SystemExit('選卡評估失敗')
    J = {t: json.load(open(R.WORK / ('cards-%d.json' % t), encoding='utf-8')) for t in {T0, draft.FAR}}
    v, bs, G = draft.value(stage, opts, 500, extra=J[draft.FAR]); near = {o: 100 * (pair_value(J[T0], (o,)) - pair_value(J[T0], ())) for o in opts}
    S = {o: 100 * v[o][0] + .3 * near[o] for o in opts}; rk = sorted(opts, key=lambda o: -S[o])
    say('  5 選 1：不拿的話之後平均 %.1f%%；' % (100 * v['（不拿）'][0]), '、'.join('%s %.2f%%（只加它 %.1f%%，第 %d 關 %+.1f）' % (o, 100 * v[o][0], 100 * v[o][1], T0, near[o]) for o in rk))
    return rk[:1], rk


if __name__ == '__main__':
    import pickcards as K
    d = B.load(); stage, ts, im = K.read_offer(d); w, rk = evaluate([t[0] for t in ts], stage, 2) if len(ts) == 8 else single([t[0] for t in ts], stage); say('  選：', '、'.join(w))
    if len(sys.argv) < 2: K.take(d, stage, ts, w)
