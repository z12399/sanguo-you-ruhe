"""銘文五選一加大場數比較：python insx.py <關數> "<五個銘文>" <評估關數,...>"""
import sys, brain as B, rogsim as R
stage, ops, Ts = int(sys.argv[1]), sys.argv[2].split(), [int(x) for x in sys.argv[3].split(',')]
d = B.load(); room = B.limit(d, stage); own = [tuple(x) for x in d['owned']]; print('可加統率', room, '能裝：', {o: [n for n, _ in own if B.ALLOW[0](o, n) and R.IID[o] not in B.C[R.CID[n]]] for o in ops[:1]})
for T in Ts:
    B.limit(d, stage); _t = T - (16 if stage < 8 else 12 if stage < 30 else 10)
    t, r = B.choose_ins(own, ops, _t, 20, tag='ix%d' % T); base = next(p for p, i, n, o in r if i == '-')
    print('第%d關池 基準 %.1f%%｜' % (t, 100 * base), '；'.join('%s→%s %.1f%%' % (i, n, 100 * p) for p, i, n, o in r if i != '-'))
