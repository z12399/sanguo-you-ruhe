"""如果再拿到某些卡，對指定敵陣的勝率會變多少。用法：python whatif.py <關數> <敵陣編號,…> <每組秒數> "" "于吉:冥阵" "于吉:冥阵 鞠义:重生5" …（每個參數是一種假設，空字串＝現況）"""
import sys, json, glob
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, opt, brain as B, libd
T, lids, secs = int(sys.argv[1]), [int(x) for x in sys.argv[2].split(',')], float(sys.argv[3]); own = [tuple(x) for x in B.load()['owned']]


def seeds(o, l):
    pos = {n: i for i, (n, _) in enumerate(o.owned)}; out = libd.seeds(o, l, 10)
    for g in glob.glob(str(R.WORK / 'ceil-3*.json')):                      # 全卡池上限隊：把有的卡留下、沒有的跳過
        for q in json.load(open(g, encoding='utf-8')).values():
            for p, c in q['good'][:8]: t = tuple(pos[R.NAME[x[0]]] for x in c[0] if R.NAME[x[0]] in pos); out.append((t, c[1], 0))
    return [c for c in dict.fromkeys(out) if len(c[0]) >= 3 and o.ok(c[0])]


def one(j):
    k, (w, l) = j; ext = [tuple(x.split(':')) for x in w.split()]; o = opt.Opt([x for x in own if x[0] not in dict(ext)] + ext, T, [l], tag='wi%d' % (k % 3)); o.rng.seed(k * 7 + 1)
    r = o.search(seeds=seeds(o, l), iters=99, wide=240, per0=8, secs=secs, final=300, quiet=True); return w, l, r[0][0], o.text(r[0][1])


J = list(enumerate((w, l) for w in sys.argv[4:] for l in lids)); out = {}
for i in range(0, len(J), 3):
    with ThreadPoolExecutor(3) as ex:
        for w, l, p, t in ex.map(one, J[i:i + 3]): out[(w, l)] = (p, t)
for w in sys.argv[4:]: print('%-24s' % (w or '現況'), ' '.join('%s%d %.0f%%' % (R.ROG[l].get('name'), l, 100 * out[(w, l)][0]) for l in lids)); print('     ', out[(w, max(lids, key=lambda l: out[(w, l)][0]))][1][:170])
