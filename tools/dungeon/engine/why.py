"""為什麼這樣排：對指定的隊伍逐張拿掉、逐個去掉銘文、換兵法，看勝率掉多少（同一組種子）。
用法：python why.py <關數> <敵陣> [場數]  （用目前規劃隊庫裡這組敵陣最好的一隊）；或在程式內呼叫 ablate()。"""
import sys
import rogsim as R, brain as B, draft
SN = {1: '雷暴', 2: '援兵', 3: '石膚', 4: '破魔', 5: '鼓舞', 6: '骨刺', 7: '爆破', 8: '復生', 9: '毀滅', 10: '術鏡', 11: '淨化', 12: '修葺', 13: '禁言', 14: '繳械', 15: '封印', 16: '暈眩'}


def ablate(team, sid, stage, lid, n=300, tag='why'):
    """team＝[(卡名, 銘文)]。回傳 (原勝率, {卡名: (拿掉卡, 去掉銘文)}, {兵法: 勝率}, 平均回合)"""
    J = [(R.deck(team), sid, 0, stage, lid)] + [(R.deck(team[:i] + team[i + 1:]), sid, 0, stage, lid) for i in range(len(team))]
    k = [i for i, (c, x) in enumerate(team) if x]; J += [(R.deck([(c, '' if j == i else x) for j, (c, x) in enumerate(team)]), sid, 0, stage, lid) for i in k]
    S = [s for s in (8, 16, 15, 12, 5, 4, 3, 1) if s != sid]; J += [(R.deck(team), s, 0, stage, lid) for s in S]; r = R.run(J, n, seed0=2024, tag=tag); p = [x['win'] / x['n'] for x in r]
    m = len(team); return p[0], {c: (p[1 + i], p[1 + m + k.index(i)] if i in k else None) for i, (c, x) in enumerate(team)}, {s: p[1 + m + len(k) + j] for j, s in enumerate(S)}, r[0]


def text(team, sid, stage, lid, n=200, tag='why'):
    """一句話的大概理由：少了哪幾張掉最多、哪個銘文最有用、兵法換掉差多少。太穩的關看不出差別，就改用高 30 關的難度看。"""
    T = stage; p, A, S, _ = ablate(team, sid, T, lid, n, tag)
    if p - min(a for a, _ in A.values()) < .06: T = stage + 30; p, A, S, _ = ablate(team, sid, T, lid, n, tag)
    x = sorted(A.items(), key=lambda z: z[1][0])[:3]; y = sorted(((c, p - b) for c, (a, b) in A.items() if b is not None), key=lambda z: -z[1])[:1]; ins = dict(team); k, v = max(S.items(), key=lambda z: z[1])
    s = ('' if T == stage else '拿第 %d 關的難度看，' % T) + '原本 %.0f%%；' % (100 * p) + '、'.join('少了%s剩 %.0f%%' % (c, 100 * a) for c, (a, b) in x)
    if y and y[0][1] >= .04: s += '；%s的%s值 %.0f%%' % (y[0][0], ins[y[0][0]], 100 * y[0][1])
    return s + ('；兵法不用%s、改%s剩 %.0f%%' % (SN[sid], SN[k], 100 * v) if p - v >= .03 else '；兵法用%s或%s差不多' % (SN[sid], SN[k]))


if __name__ == '__main__':
    T, l = int(sys.argv[1]), int(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 300; own = [tuple(x) for x in B.load()['owned']]; ins = dict(own)
    C = [([(c, ins[c]) for c in r[0]], r[1]) for r in draft.own_rows(own, l, 10)]; C = [(t, s) for t, s in C if R.cost(R.deck(t)) <= R.cap(T)]
    q = R.run([(R.deck(t), s, 0, T, l) for t, s in C], 200, tag='why'); t, s = max(zip(C, q), key=lambda z: z[1]['win'])[0]; p, A, S, r = ablate(t, s, T, l, n)
    print('%s%d 第%d關 兵法%s 勝率 %.0f%%，平均 %.1f 回合，我方剩 %.1f 張' % (R.ROG[l].get('name'), l, T, SN[s], 100 * p, r['round'], r['left_down']))
    for c, x in t: a, b = A[c]; print('  %s%s 拿掉 %.0f%%%s' % (c, '[%s]' % x if x else '', 100 * a, '' if b is None else '，去銘文 %.0f%%' % (100 * b)))
    print('  換兵法', ' '.join('%s %.0f' % (SN[k], 100 * v) for k, v in sorted(S.items(), key=lambda z: -z[1])))
