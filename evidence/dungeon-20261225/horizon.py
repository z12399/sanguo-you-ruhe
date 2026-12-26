"""現有的牌往後推，勝率掉多快：每組 300 系列敵陣拿目前最好的幾隊（第 300 關後才出現的敵陣，借用其他敵陣的好隊），在幾個關數各打一輪。
印出各關數的平均勝率、平均每關要用掉幾次重置＋刷新，以及用完手上次數大約會停在第幾關。用法：python horizon.py [場數]"""
import sys, json
import rogsim as R, brain as B, draft, libd

draft.SOFT = 0                                             # 這裡要純粹的次數
TS = (188, 200, 201, 220, 240, 260, 280, 300, 301, 320, 340)
draft.TOP = 339                                            # 第 301 關後新出現的 329～338 也算進來


def table(n=120, tag='hz', TS=TS):
    d = B.load(); own = [tuple(x) for x in d['owned']]; ins = dict(own); L = [l for l in R.ROG if 200 <= l < draft.TOP]; C = {}
    for l in L:
        C[l] = [(tuple(r[0]), r[1]) for r in draft.own_rows(own, l, 5)]
    pool = list(dict.fromkeys(C[l][0] for l in L if C[l]))
    for l in L:
        if len(C[l]) < 3: C[l] = list(dict.fromkeys(C[l] + pool))
    J = [(l, T, c) for l in L for T in TS for c in C[l] if l in R.level_ids(T) and R.cost(R.deck([(a, ins[a]) for a in c[0]])) <= R.cap(T)]
    r = R.run([(R.deck([(a, ins[a]) for a in c[0]]), c[1], 0, T, l) for l, T, c in J], n, seed0=88, tag=tag); P = {}
    for (l, T, c), x in zip(J, r): P[(l, T)] = max(P.get((l, T), 0), x['win'] / x['n'])
    return L, P


if __name__ == '__main__':
    L, P = table(int(sys.argv[1]) if len(sys.argv) > 1 else 120)
    json.dump([[l, T, p] for (l, T), p in P.items()], open(R.WORK / 'horizon.json', 'w')); st = libd.stage_now(B.load()); left = 20 if 'left' not in B.load() else sum(B.load()['left'].values())
    ids = lambda T: [l for l in L if l in R.level_ids(T)]; U = {T: sum(draft.use(P[(l, T)]) for l in ids(T)) / len(ids(T)) for T in TS}
    for T in TS: print('第%d關 平均勝率 %.1f%% 每關用掉 %.2f 次｜最低' % (T, 100 * sum(P[(l, T)] for l in ids(T)) / len(ids(T)), U[T]), ' '.join('%s%d:%.0f' % (R.ROG[l].get('name'), l, 100 * P[(l, T)]) for l in sorted(ids(T), key=lambda l: P[(l, T)])[:12]))
    def at(s):
        a = max([T for T in TS if T <= s], default=TS[0]); b = min([T for T in TS if T >= s], default=TS[-1]); return U[a] if a == b else U[a] + (U[b] - U[a]) * (s - a) / (b - a)
    s, u = st, 0
    while u < left and s < 600: u += at(R.virtual(s)); s += 1
    print('從第 %d 關起，剩 %d 次，只靠現有的牌大約停在第 %d 關' % (st, left, s))
