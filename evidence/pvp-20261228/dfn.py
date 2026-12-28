"""防守隊：我方隊放在防守方（跨服城牆 ×1.5＝67,500），被假設對手進攻；量守住率與其中拖滿 40 回合的比例。"""
from s2 import *
TEAMS = {**OLD, **MECH, '李儒董襲護牆': [LR, DX, MO, YJ, JY, ZC, CR, CW]}


if __name__ == '__main__':
    N = 10; J, K = [], []
    P = [(k, u) for k, u in pool().items() if k[0][0] in 'ABC' and k[1] in ('蜀隊', '魏隊', '吳隊', '群雄呂布', '左慈貂蟬賈詡', '諸葛果張仲景')] \
        + [(k, u) for k, u in pool().items() if k[0][0] == 'D' and k[1] in ('魔孟獲魔關羽', '孫魯育張仲景')]
    for nm, t in TEAMS.items():
        for s, g in STR:
            try: a = mine('／'.join(t), s, g)
            except ValueError as e: print(nm, e); break
            for (tier, _), u in P:
                J.append((u, a, 'cross')); K.append((nm, s, g, tier))
    print(len(J) * N, '場', flush=True)
    R = run(J, N, 914_000_000, 'dfn', procs=6); S, TO = {}, {}
    for k, r in zip(K, R):
        S.setdefault(k, []).append(100 - r['win'] / N * 100); TO.setdefault(k[:3], []).append(r['timeout'] / N * 100)
    pickle.dump((K, R), open(WORK / 'dfn.pkl', 'wb'))
    table(S, list(dict.fromkeys(k[3] for k in K)))
    print('拖滿 40 回合 %', {k: round(sum(v) / len(v), 1) for k, v in TO.items()})
