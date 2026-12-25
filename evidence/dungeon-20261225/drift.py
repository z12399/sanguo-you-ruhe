"""同一批隊伍放到更後面的關卡，勝率掉多少（每關 logit 下降量）。用法：python drift.py"""
import glob, json, math, collections, sys
import rogsim as R, libd, brain as B
own = dict(map(tuple, B.load()['owned'])); J = []
for g in glob.glob(str(R.WORK / '*clate*.jsonl')):
    for s in map(json.loads, open(g, encoding='utf-8')):
        if .15 < s['p'] < .995: J.append((tuple(R.deck([tuple(x) for x in s['teams'][0][0]])), s['teams'][0][1], s['l'], 124))
for l in R.level_ids(95):
    for t, sid, p, T in libd.rows(l)[:2]:
        if all(n in own for n in t): J.append((tuple(R.deck([(n, own[n]) for n in t])), sid, l, 90))
Ts = (90, 110, 124, 140, 155, 170, 185); lg = lambda p: math.log(max(.004, min(.996, p)) / (1 - max(.004, min(.996, p)))); out = collections.defaultdict(dict)
for T in Ts:
    r = R.run([(d, s, 0, T, l) for d, s, l, t0 in J], 150, seed0=9, tag='dr')
    for j, o in zip(J, r): out[j][T] = o['win'] / o['n']
for a, name in ((90, '前段敵陣（現有隊）'), (124, '第 120 關後敵陣（抽樣隊）')):
    q = [out[j] for j in J if j[3] == a]; print(name, len(q), '隊：', ' '.join('%d關 %.0f%%' % (T, 100 * sum(x[T] for x in q) / len(q)) for T in Ts))
    q2 = [x for x in q if .1 < x[a] < .97]
    if q2: print('   每關 logit 變化：', ' '.join('%d→%d %.3f' % (u, v, sum(lg(x[v]) - lg(x[u]) for x in q2) / len(q2) / (v - u)) for u, v in zip(Ts, Ts[1:])))
