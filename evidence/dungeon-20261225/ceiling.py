"""某敵陣的理論上限：探地牢會出的卡（指定卡池）與五／六階銘文全部開放，從已知好隊與隨機隊出發找最強隊。
用法：python ceiling.py <關數> <敵陣編號> <秒數> <卡池，如 0123>"""
import collections, glob, json, sys, types
import rogsim as R
T, lid, secs, pools = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
src = open('fullpool.py', encoding='utf-8').read().split("\nout = {}\n")[0]          # 只借用搜尋類別，不跑它的主程式
sys.argv = ['fullpool.py', str(T), '0', '1', str(int(secs)), str(lid), pools]; m = types.ModuleType('fp'); exec(compile(src, 'fullpool.py', 'exec'), m.__dict__)
o = m.Full(T, lid, 'cg%d' % lid); o.rng.seed(); allow = set(m.ids); seeds = []
for g in glob.glob(str(R.WORK / 'clate-*.jsonl')):
    for s in map(json.loads, open(g, encoding='utf-8')):
        if s['l'] in (lid,) or (300 <= lid and R.ROG[s['l']].get('name') == R.ROG[lid].get('name')):
            seeds += [(tuple(R.deck([tuple(x) for x in t])), sid, 0) for t, sid, _ in s['teams'][:3] if s['p'] > .1]
for g in glob.glob(str(R.WORK / 'fp125-*.json')) + glob.glob(str(R.WORK / 'ceil-*.json')):
    for l, v in json.load(open(g, encoding='utf-8')).items():
        if R.ROG[int(l)].get('name') == R.ROG[lid].get('name'): seeds += [(tuple(tuple(x) for x in c[0]), c[1], 0) for p, c in v['good'][:12]]
seeds = [c for c in dict.fromkeys(seeds) if all(x[0] in allow for x in c[0]) and o.ok(c[0])]
r = o.search(seeds=seeds, iters=99, wide=320, per0=10, secs=secs, final=500, quiet=True); best = r[0][0]
good = [c for c in o.top(300) if o.stat[c][1] >= 50 and o.stat[c][0] / o.stat[c][1] >= best - .1]; cnt = collections.Counter(R.NAME[x[0]] for c in good for x in c[0])
print('第%d關 %s(%d) 種子 %d，%d 萬場，上限約 %.0f%%' % (T, R.ROG[lid].get('name'), lid, len(seeds), o.fights // 10000, 100 * best))
for p, c in r[:3]: print('  %.0f%% %s' % (100 * p, o.text(c)))
print('  常見：', ' '.join('%s%d' % (n, 100 * v / len(good)) for n, v in cnt.most_common(14)), flush=True)
json.dump({lid: dict(best=best, good=[[o.stat[c][0] / o.stat[c][1], c] for c in good[:60]])}, open(R.WORK / ('ceil-%d-%s.json' % (lid, pools)), 'w'))
