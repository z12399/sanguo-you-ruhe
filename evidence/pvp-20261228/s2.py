"""第一輪篩選（一批跑完）：現有隊＋機制隊 × 兵法，對高一階、滿養、頂級卡的假設對手。跨服城牆 ×1.5。"""
from opp import *
from teams import *
import pickle
OLD = {
    '童淵呂布龐德＋文鴦華佗': [TY, LB, PD, XS, ZC, WY, HT],
    '童淵呂布龐德＋董襲曹仁': [TY, LB, PD, DX, ZC, CR, CW],
    '童淵王越龐德': [TY, WANGY, PD, XS, ZJ, YJ1, ZC],
    '童淵沙摩柯龐德': [TY, MO, PD, ZJ, DX, ZC, BS, YJ1],
    '沙摩柯于吉李儒': [MO, YJ, JY, DX, ZC, LR, BS, XS],
    '沙摩柯于吉陳武': [YJ, CW, MO, JY, DX, ZC, XS, ZJ],
    '沙摩柯于吉陳武（李儒）': [MO, YJ, JY, DX, ZC, LR, CW, XS],
}
STR = [('石膚', 3), ('復生', 4), ('鼓舞', 3)]


def table(S, ts):
    names = list(dict.fromkeys(k[:3] for k in S)); V = {}
    for k in names:
        V[k] = [sum(S[k + (t,)]) / len(S[k + (t,)]) for t in ts]
    print(' '.join(t[:5] for t in ts))
    for k in sorted(names, key=lambda k: -sum(V[k])):
        print(' '.join('%5.1f' % x for x in V[k]), k)
    return V


if __name__ == '__main__':
    N = 10; P = [(k, u) for k, u in pool().items() if k[0][0] in 'BD' or k[0][:2] == 'C2' or k[1] in ('蜀隊', '群雄呂布', '左慈貂蟬賈詡', '諸葛果張仲景')]
    J, K = [], []
    for nm, t in {**OLD, **MECH}.items():
        for s, g in STR:
            a = mine('／'.join(t), s, g)
            for (tier, _), u in P:
                J.append((a, u, 'cross')); K.append((nm, s, g, 'C 滿養' if tier[0] == 'C' else tier))
    print(len(J), '組', len(J) * N, '場', flush=True)
    R = run(J, N, 913_000_000, 's2', procs=6); S = {}
    for k, r in zip(K, R):
        S.setdefault(k, []).append(r['win'] / N * 100)
    pickle.dump((K, R), open(WORK / 's2.pkl', 'wb'))
    table(S, list(dict.fromkeys(k[3] for k in K)))
