"""自動選卡：讀候選 → 兩個關段評估（cards.py）→ 最好的幾種兩張組合再對弱勢敵陣補搜（pairs.py）→ 選卡。
用法：python autopick.py [只算不選＝dry]"""
import itertools, json, os, subprocess, sys, time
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


def single(opts, stage):
    """第 100 關後 5 選 1：pickone.py 把每張候選放進各敵陣目前最強隊再局部搜尋（隊伍會存進規劃隊庫），
    再用 draft.py 模擬之後的 5 選 1，選長期平均最高的。"""
    import draft, pickone, goals
    pre = R.WORK / 'presel.json'                           # 暫停時先算好的（python autopick.py pre <關數> 候選…）：同一關、同一批候選就直接用
    try: q = json.load(open(pre, encoding='utf-8'))
    except Exception: q = {}
    if q.get('stage') == stage and sorted(q['opts']) == sorted(opts): single.why = q['why']; say('  用暫停時先算好的結果：', q['say']); return q['w'], q['rk']
    if (R.WORK / 'quick').exists():                       # 求快（到第 400 關就好）：剩下的卡放進長期模擬都一樣，只看計畫有沒有在等，沒有就選平均較強的，不模擬
        G = {x[1]: v[0] / goals.PD for x, v in (goals.plan([tuple(x) for x in B.load()['owned']]) or {}).items() if x[0] == '卡' and x[1] in opts}; rk = sorted(opts, key=lambda o: (-G.get(o, 0), -draft.LATE.get(o, 0)))
        single.why = '計畫在等這張，值 %.2f 次' % G[rk[0]] if G.get(rk[0], 0) > .02 else '五張都不是計畫在等的，選平均較強的'; say('  求快選卡（不模擬）：', '、'.join('%s %.2f' % (o, G.get(o, 0)) for o in rk)); return rk[:1], rk
    busy = R.WORK / 'busy'; busy.write_text('pick')
    Z = None
    try:
        if goals.plan([tuple(x) for x in B.load()['owned']]) is not None: Z = pickone.gains(opts, stage, 7., tag='pp', plan=True)      # 用「計畫的銘文都到齊」的配置評
        if Z and stage > 221: base, G, wt = Z               # 第 226 關起只看計畫配置：眼前的關卡都有 99%，新卡要到第 300 關後才有差；省一半時間（原本兩種配置各算 4 分鐘）
        else: busy.write_text('pick'); base, G, wt = pickone.gains(opts, stage, 7.)
    finally: busy.unlink(missing_ok=True)
    c2 = lambda o: sum(Z[2][l] * draft.use(max(p, Z[1][o].get(l, 0) if o else 0)) for l, p in Z[0].items()) if Z else 0; far = {o: c2(None) - c2(o) for o in opts}
    cost = lambda o: sum(wt[l] * draft.use(max(p, G[o].get(l, 0) if o else 0)) for l, p in base.items()); b0 = cost(None)
    extra = [dict(l=l, pool=[[[], base[l]]] + [[[o], G[o][l]] for o in opts if l in G[o]]) for l in base]; v, bs, _ = draft.value(stage, opts, 400, extra=extra); GO = {x[1]: c[0] for x, c in goals.credit([tuple(x) for x in B.load()['owned']], wt, base).items() if x[0] == '卡' and x[1] in opts}; rk = sorted(opts, key=lambda o: v[o][0] - .5 * (b0 - cost(o)) - GO.get(o, 0) - far[o])      # 長期模擬的差距多半在誤差內，馬上的幫助也算一半
    say('  5 選 1：現有平均勝率 %.1f%%；到第 %d 關預期用掉的次數：不拿 %.1f、' % (100 * sum(wt[l] * p for l, p in base.items()) / sum(wt.values()), draft.END, v['（不拿）'][0]), '、'.join('%s %.1f（馬上少 %.1f、計畫湊齊後少 %.1f%s）' % (o, v[o][0], b0 - cost(o), far[o], '、目標隊缺它值 %.1f' % GO[o] if GO.get(o, 0) >= .05 else '') for o in rk))
    say('  最好的一張幫到：', ' '.join('%s%d %.0f→%.0f' % (R.ROG[l].get('name'), l, 100 * base[l], 100 * p) for l, p in sorted(G[rk[0]].items(), key=lambda z: base[z[0]] - z[1])[:8] if p > base[l] + .02))
    up = sorted(((p - base[l], l, p) for l, p in G[rk[0]].items() if p - base[l] >= .02), reverse=True)[:4]; single.why = ('目標隊在等這張；' if GO.get(rk[0], 0) >= .05 else '') + '馬上少用 %.1f 次刷新或重置（其他候選 %s）；' % (b0 - cost(rk[0]), '、'.join('%s %.1f' % (o, b0 - cost(o)) for o in rk[1:])) + '、'.join('%s隊 %.0f→%.0f%%' % (R.ROG[l].get('name'), 100 * base[l], 100 * p) for _, l, p in up)
    return rk[:1], rk


if __name__ == '__main__':
    if sys.argv[1:2] == ['pre']:                           # 只算不碰模擬器
        st, opts = int(sys.argv[2]), sys.argv[3:]; out = []; say0 = say; say = lambda *a: (out.append(' '.join(map(str, a)).strip()), say0(*a)); w, rk = single(opts, st)
        (R.WORK / 'presel.json').write_text(json.dumps(dict(stage=st, opts=opts, w=w, rk=rk, why=single.why, say=out[0] if out else ''), ensure_ascii=False), encoding='utf-8'); say0('選', w, single.why); raise SystemExit
    import pickcards as K
    d = B.load(); stage, ts, im = K.read_offer(d); w, rk = evaluate([t[0] for t in ts], stage, 2) if len(ts) == 8 else single([t[0] for t in ts], stage); say('  選：', '、'.join(w))
    if len(sys.argv) < 2: K.take(d, stage, ts, w)
