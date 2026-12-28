"""定稿複驗：防守隊、血戰與競技場城牆、限定模式選定隊。全部新種子。"""
import sys
from s7 import *
PICK = {'巾幗': (0, '鼓舞', 3), '魏': (0, '復生', 5), '蜀': (1, '復生', 5), '吳': (2, '復生', 3), '群': (0, '復生', 3), '男子': (0, '復生', 4), 'A 卡以下': (0, '雷暴', 3)}


def attackers():
    H = {(t, k): u for (t, k), u in pool().items() if t[0] in 'ABC'}
    for lab, st, lv, plv in (('同練度', 0, 70, 76), ('滿星90', 1, 90, 90)):
        for n, t, s, g in (('甲', T1, '復生', 3), ('乙', T2, '復生', 5), ('童淵王越', MIRROR['童淵王越龐德'], '復生', 4)):
            H['同套強隊來打 ' + lab, n] = mirror(t, st, lv, plv, s, g)
    return H


def part(w):
    if w == 'dfn':
        N = 24; J, K = [], []
        D = {'甲': T1, '乙': T2, '童淵王越龐德': MIRROR['童淵王越龐德'], '甲 甄姬→鮑三娘': C4['甲'] if '甲' in C4 else C4['甄姬→鮑三娘（鎮魂沉默）'], '甲 甄姬→李儒': MENG['甲 甄姬→李儒']}
        for nm, t in D.items():
            for s, g in (('復生', 3), ('復生', 4), ('鼓舞', 3), ('石膚', 3)):
                a = mine('／'.join(t), s, g)
                for k, u in attackers().items(): J.append((u, a, 'cross')); K.append((nm, s, g, k[0]))
        print(len(J) * N); R = run(J, N, 920_000_000, 's8d', procs=6); S = {}
        for k, r in zip(K, R): S.setdefault(k, []).append(100 - r['win'] / N * 100)
        table(S, list(dict.fromkeys(k[3] for k in K)))
    if w == 'mode':
        H = {k: v for k, v in verify_pool().items() if k[0][:2] in ('同套', 'A ', 'B ', 'C ')}
        H = {((k[0][:2] if k[0][:2] == '同套' else k[0][0] + ('呂綺玲' if '呂綺玲' in k[0] else '')), *k): v for k, v in H.items()}
        for m in ('arena', 'blood'):
            print(m); go({'甲': T1, '乙': T2}, [('復生', 3), ('復生', 5), ('鼓舞', 3)], 24, 921_000_000, 's8' + m, mode=m, H=H)
    if w == 'dfn2':  # 選定的防守隊換種子、逐類列出；競技場 ×1.2 與跨服 ×1.5 都跑
        N = 60; J, K = [], []
        for m in ('cross', 'arena'):
            for nm, t, s, g in (('乙', T2, '復生', 4), ('甲', T1, '復生', 4)):
                a = mine('／'.join(t), s, g)
                for k, u in attackers().items(): J.append((u, a, m)); K.append((m + nm, s, g, k[0], k[1]))
        R = run(J, N, 923_000_000, 's8d2', procs=6); S = {}
        for k, r in zip(K, R): S.setdefault(k[:4], []).append(100 - r['win'] / N * 100)
        table(S, list(dict.fromkeys(k[3] for k in K)))
        for k, r in zip(K, R):
            if k[0] == 'cross乙': print('%.0f' % (100 - r['win'] / N * 100), k[3], k[4], end='；')
    if w == 'lim':
        N = 60; J, K = [], []
        for m, (i, s, g) in PICK.items():
            a = mine('／'.join(([LIMIT[m]] + LIM2.get(m, []))[i]), s, g)
            for tier, u in opps(m): J.append((a, u, 'cross')); K.append((m, s, g, tier))
        a = mine('／'.join(T2), '復生', 5)
        for tier, u in opps('男子'): J.append((a, u, 'cross')); K.append(('男子（乙隊）', '復生', 5, tier))
        R = run(J, N, 922_000_000, 's8l', procs=6); S = {}
        for k, r in zip(K, R): S.setdefault(k, []).append(r['win'] / N * 100)
        table(S, list(TIER))


if __name__ == '__main__':
    part(sys.argv[1])
