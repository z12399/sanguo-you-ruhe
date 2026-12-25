"""對指定敵陣做一次加深搜尋並印出結果。用法：python deepone.py <關數> <敵陣編號,...> [秒數]"""
import sys, time, json
import rogsim as R, brain as B, libd, deepw, opt
if __name__ == '__main__':
    T = int(sys.argv[1]); secs = float(sys.argv[3]) if len(sys.argv) > 3 else 45; d = B.load(); own = [tuple(x) for x in d['owned']]
    for l in map(int, sys.argv[2].split(',')):
        t0 = time.time(); o = opt.Opt(own, T, [l], tag='do%d' % l); o, r = deepw.deep(own, T, l, secs, seeds=libd.seeds(o, l, 20))
        print('第%d關 %s %s（%.0f 秒）' % (T, R.ROG[l].get('name'), o.info, time.time() - t0))
        for p, c in r[:4]: print('  %.1f%% %s' % (100 * p, o.text(c)), flush=True)
        new = [[[o.owned[i][0] for i in c[0]], c[1], round(p, 3), T] for p, c in r]; old = [x for x in libd.rows(l) if [x[0], x[1]] not in [[y[0], y[1]] for y in new]]
        (libd.D / ('%d.json' % l)).write_text(json.dumps(new + old[:16], ensure_ascii=False), encoding='utf-8')
