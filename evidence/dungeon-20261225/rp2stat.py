import collections, json, math, sys, rogsim as R
rows = [json.loads(l) for l in open(R.WORK / 'rp2.jsonl', encoding='utf-8')]
for s in (75, 110):
    v = [r for r in rows if r['st'] == s]
    if not v: continue
    le = collections.defaultdict(list)
    for r in v: le[r['l']].append(r['p'])
    print('第%d關 %d 次 平均 %.0f%%｜' % (s, len(v), 100 * sum(r['p'] for r in v) / len(v)), ' '.join('%s%.0f' % (R.ROG[l].get('name'), 100 * sum(x) / len(x)) for l, x in sorted(le.items(), key=lambda z: sum(z[1]) / len(z[1]))))
own, use = collections.Counter(), collections.Counter(); ins = collections.defaultdict(collections.Counter)
for r in rows:
    for n in r['own']: own[n] += 1
    for d in r['decks']:
        for n, i in d: use[n] += 1 / len(r['decks']); ins[n][i] += 1 / len(r['decks'])
pr = lambda n: (use[n] + 1.0) / (own[n] + 5)          # 往 20% 收縮
P = {n: round(pr(n), 3) for n in own}
json.dump(P, open(R.WORK / 'late.json', 'w', encoding='utf-8'), ensure_ascii=False)
t = sorted(own, key=pr, reverse=True)
print(len(rows), '｜', '  '.join('%s %.0f%%(%d)' % (n, 100 * pr(n), own[n]) for n in t[:90]))
print('常見銘文：', '  '.join('%s:%s' % (n, '/'.join(i for i, _ in ins[n].most_common(3))) for n in t[:24]))
sid = collections.Counter(r['sid'] for r in rows); print('兵法', sid.most_common())
