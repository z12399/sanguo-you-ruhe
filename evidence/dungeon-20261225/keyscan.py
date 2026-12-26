"""關鍵卡掃描：對打不贏的敵陣，把每張還沒拿到的卡輪流設成「一定要有」，在低關數（預設第 120 關）各給幾秒搜尋，看哪張卡能打開局面。
must.py 對賀齊隊就是這樣發現的：指定凌操之後從 0% 變成 100%。結果印出來，再把前幾名拿去 must.py 爬坡。
用法：SG_NICE=10 python keyscan.py <敵陣> [關數] [每張秒數]"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, draft, target, must, climb


def main(l, T=120, secs=12.):
    own = [tuple(x) for x in B.load()['owned']]; new = draft.pool({n for n, _ in own}); lw = target.liked(); names = [n for n, _ in own] + new; out = []; t0 = time.time()
    print('%s%d 第%d關，每張 %.0f 秒' % (R.ROG[l].get('name'), l, T, secs), flush=True)

    def one(j):
        i, c = j; o = must.Must(own, new, T, [l], lw, tag='ks%d' % (i % 3), mix=.5); o.maxneed = 7; o.must = (names.index(c),) if c else (); o.rng.seed(1000 + i)
        r = o.search(seeds=[], wide=400, secs=secs, final=200); return r[0][0], o.mar[r[0][1]][0] / max(1, o.mar[r[0][1]][1]), c, target.show(o, r[0][1])
    J = list(enumerate([''] + new))
    for i in range(0, len(J), 3):
        with ThreadPoolExecutor(3) as ex: out += ex.map(one, J[i:i + 3])
        climb.idle()
    out.sort(key=lambda x: (-x[0], -x[1]))
    for p, m, c, t in out[:12] + [x for x in out[12:] if not x[2]]: print('  %3.0f%% %5.1f %s｜%s' % (100 * p, m, c or '（不指定）', t), flush=True)
    print('  其餘：' + ' '.join('%s%.0f' % (c or '不指定', 100 * p) for p, _, c, _ in out[12:]), '%.0f 秒' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    for l in map(int, sys.argv[1].split(',')): main(l, int(sys.argv[2]) if len(sys.argv) > 2 else 120, float(sys.argv[3]) if len(sys.argv) > 3 else 12.)
