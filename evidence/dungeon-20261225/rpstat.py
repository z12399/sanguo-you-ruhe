import collections, json, math, sys, rogsim as R
rows = [json.loads(l) for l in open(R.WORK / 'rp.jsonl', encoding='utf-8')]
if len(sys.argv) > 1: rows = [r for r in rows if r['st'] in map(int, sys.argv[1].split(','))]
by = collections.defaultdict(list)
for r in rows: by[r['st']].append(r['p'])
for s, v in sorted(by.items()):
    v.sort(); print('第%d關 %d 次 平均 %.0f%%  ≥90%%：%.0f%%  <50%%：%.0f%%' % (s, len(v), 100 * sum(v) / len(v), 100 * sum(x >= .9 for x in v) / len(v), 100 * sum(x < .5 for x in v) / len(v)))
le = collections.defaultdict(list)
for r in rows: le[(r['st'], r['l'])].append(r['p'])
for s in sorted(by): print(s, ' '.join('%d%s:%.0f' % (l, R.ROG[l].get('name'), 100 * sum(v) / len(v)) for (t, l), v in sorted(le.items()) if t == s))
own, use = collections.Counter(), collections.Counter()
base = {k: sum(v) / len(v) for k, v in le.items()}
gain = collections.defaultdict(list)
for r in rows:
    for n in set(r['own']): own[n] += 1; gain[n].append(r['p'] - base[(r['st'], r['l'])])
    for n in r['used']: use[n] += 1
tab = sorted(((use[n] / own[n], own[n], n, 100 * sum(gain[n]) / len(gain[n])) for n in own if own[n] >= 4), reverse=True)
print('被用比率（持有時）：'); print('  '.join('%s %.0f%%/%d(%+.0f)' % (n, 100 * a, k, g) for a, k, n, g in tab[:75]))
