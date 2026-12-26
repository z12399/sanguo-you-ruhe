"""把一支隊伍的每張卡換上每一種會出現的銘文、每一種兵法、或換掉一張卡，各打一些場，看哪個改動最有幫助。用來從追蹤到的死因直接找解法。
用法：python vary.py <關數> <敵陣> "<卡[銘文]、卡…>" <兵法> [第一輪場數，預設 30] [ins,sid,card 要掃哪些，預設 ins,sid]"""
import sys, time
import rogsim as R, brain as B, draft, target
from core import parse

if __name__ == '__main__':
    T, l, team, sid = int(sys.argv[1]), int(sys.argv[2]), parse(sys.argv[3]), int(sys.argv[4]); q0 = int(sys.argv[5]) if len(sys.argv) > 5 else 30; what = (sys.argv[6] if len(sys.argv) > 6 else 'ins,sid').split(','); t0 = time.time(); X = [('原隊', team, sid)]
    if 'ins' in what: X += [('%s[%s]' % (n, op), team[:i] + [(n, op)] + team[i + 1:], sid) for i, (n, o) in enumerate(team) for op in target.OPS if op != o and R.IID[op] not in B.C[R.CID[n]]]
    if 'sid' in what: X += [('兵法%d' % s, team, s) for s in range(1, 17) if s != sid]
    if 'card' in what:
        own = [tuple(x) for x in B.load()['owned']]; have = {n for n, _ in team}; al = [x for x in own if x[0] not in have] + [(c, '') for c in draft.pool({n for n, _ in own}) if c not in have]
        X += [('%s→%s%s' % (team[i][0] if i < len(team) else '加', x[0], '[%s]' % x[1] if x[1] else ''), team[:i] + [x] + team[i + 1:], sid) for i in range(len(team) + (len(team) < 8)) for x in al]
    X = [x for x in X if R.cost(R.deck(x[1])) <= R.cap(T)]; TT = (T - 4, T + 8)
    for q, sd, n in ((q0, 5, 60), (200, 6, 16), (800, 7, 12)):
        D = [tuple(R.deck(x[1])) for x in X]; z = R.run([(d, x[2], 0, t, l) for t in TT for d, x in zip(D, X)], q // 2, seed0=sd, tag='vy'); m = len(X)
        P = [(z[i]['win'] / z[i]['n'] + z[i + m]['win'] / z[i + m]['n']) / 2 for i in range(m)]; o = sorted(range(m), key=lambda i: -(P[i] + (9 if X[i][0] == '原隊' else 0)))[:n]; X, P = [X[i] for i in o], [P[i] for i in o]
    print('%s%d 第%d關 原隊 %.0f%%（%.0f 秒）' % (R.ROG[l].get('name'), l, T, 100 * P[0], time.time() - t0), '、'.join('%s %.0f' % (x[0], 100 * p) for x, p in zip(X[1:], P[1:])))
