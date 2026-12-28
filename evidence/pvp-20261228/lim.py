"""限定模式：我方只用該模式能上的現有卡，對同模式的假設對手，A／B／C 三級；兵法一起比。"""
from opp import *
from teams import *
import pickle
STR = [('鼓舞', 3), ('援兵', 3), ('石膚', 3), ('復生', 4), ('雷暴', 3)]


def opps(mode):
    for t, (lv, plv) in TIER.items():
        for o in LIMIT_OPP[mode]:
            yield t, (squad(o, lv, plv) if isinstance(o, list) else opp(o, lv, plv))


if __name__ == '__main__':
    N = 60; J, K = [], []
    for mode, t in LIMIT.items():
        for s, g in STR:
            a = mine('／'.join(t), s, g)
            for tier, u in opps(mode):
                J.append((a, u, 'cross')); K.append((mode, s, g, tier))
    print(len(J) * N, '場'); R = []
    for i in range(0, len(J), 50):
        R += run(J[i:i + 50], N, 912_000_000, 'lim')
    S = {}
    for k, r in zip(K, R):
        S.setdefault(k, []).append(r['win'] / N * 100)
    pickle.dump(S, open(WORK / 'lim.pkl', 'wb'))
    for mode in LIMIT:
        for s, g in STR:
            print(mode, s, g, ' '.join('%5.1f' % (sum(S[mode, s, g, t]) / len(S[mode, s, g, t])) for t in TIER))
