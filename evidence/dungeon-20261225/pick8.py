"""開局 20 選 8：late＝第 90 關強隊會用到哪幾張；early <組號...>＝該 8 張在第 5 關對 10 組敵陣的固定隊勝率。"""
import collections, glob, itertools, json, sys
import numpy as np, rogsim as R, opt
O = '华佗 甘宁 皇甫嵩 孟优 花曼 孙策 董卓 张宝 朵思大王 乐进 貂蝉 卢植 太史享 凌统 文鸳 于禁 张春华 孙匡 孙静 朱俊'.split()
SETS = ['于禁 朵思大王 张宝 皇甫嵩 卢植 朱俊 华佗 甘宁', '于禁 朵思大王 张宝 皇甫嵩 卢植 孙匡 甘宁 华佗', '于禁 朵思大王 张宝 皇甫嵩 卢植 乐进 甘宁 孟优',
        '于禁 朵思大王 张宝 皇甫嵩 卢植 甘宁 孙策 乐进', '朵思大王 甘宁 皇甫嵩 卢植 朱俊 乐进 华佗 孟优', '于禁 朵思大王 张宝 皇甫嵩 甘宁 乐进 凌统 孙匡',
        '于禁 朵思大王 张宝 皇甫嵩 卢植 花曼 甘宁 华佗', '于禁 朵思大王 卢植 皇甫嵩 朱俊 张宝 孙匡 乐进',
        '甘宁 皇甫嵩 张宝 朵思大王 乐进 卢植 于禁 孙匡', '甘宁 皇甫嵩 孟优 张宝 朵思大王 卢植 于禁 孙匡', '甘宁 皇甫嵩 孟优 花曼 张宝 朵思大王 卢植 于禁', '甘宁 皇甫嵩 花曼 张宝 朵思大王 乐进 卢植 于禁']
SETS = [s.split() for s in SETS]
if sys.argv[1] == 'late':
    masks, use, ps = [], collections.Counter(), []
    for f in sorted(glob.glob(str(R.WORK / 'cu90-*.json'))):
        d = json.load(open(f, encoding='utf-8')); m = set(); ps.append(d['p'])
        for k in d['decks']:
            ns = {x[0] for x in k}; m.add(sum(1 << i for i, n in enumerate(O) if n in ns))
            for n in ns & set(O): use[n] += 1 / len(d['decks'])
        masks.append(sorted(m))
    print('第90關近最佳隊用到開局卡的比率：', ' '.join('%s%.0f%%' % (n, 100 * use[n] / len(masks)) for n in sorted(O, key=lambda n: -use[n])))
    print('不靠任何開局卡就夠強的敵陣：%d/%d' % (sum(0 in m for m in masks), len(masks)))
    subs = np.array([sum(1 << i for i in c) for c in itertools.combinations(range(20), 8)], dtype=np.int64)
    cov = np.zeros(len(subs), int)
    for m in masks: cov += np.any([(subs & x) == x for x in m], axis=0)
    val = np.zeros(len(subs))
    for i, n in enumerate(O): val += ((subs >> i) & 1) * use[n]
    for j in np.lexsort((-val, -cov))[:6]: print('涵蓋 %d/%d' % (cov[j], len(masks)), ' '.join(n for i, n in enumerate(O) if subs[j] >> i & 1))
    for k, s in enumerate(SETS):
        b = sum(1 << O.index(n) for n in s); print('組%d 涵蓋 %d' % (k, sum(any(b & x == x for x in m) for m in masks)), ' '.join(s))
else:
    ST = int(sys.argv[2])
    for k in map(int, sys.argv[3:]):
        o = opt.Opt([(n, '') for n in SETS[k]], ST, list(range(1, 11)), tag='p8%d_%d' % (k, ST))
        p, c = o.search(iters=6, wide=200, per0=10, secs=11, final=300, quiet=True)[0]
        print('組%d 第%d關固定隊 %.1f%%' % (k, ST, 100 * p), o.text(c), flush=True)
