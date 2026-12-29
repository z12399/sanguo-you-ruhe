"""A 卡競賽：只針對榜首三隊雙吞找克制隊。我方一律 80 級滿星、玩家 76 級。
隊伍寫法：'夏侯霸.貪狼 程普.神速 王悅.城衛 …'（卡.銘文，可接 .等級）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pvp-20261229'))
_a, sys.argv = sys.argv, sys.argv[:1]
from real import *
sys.argv = _a
MAXS = {n: {3: 4, 2: 3, 1: 2, 0: 1}[int(G.CARD[i].get('Rare'))] for n, i in IDS.items()}
ALIAS = {'曹沖': '曹衝', '文醜': '文丑'}
LV = 76


def team(t, s, g, plv=LV):
    cs = []
    for x in t.split():
        n, *r = x.split('.'); n = ALIAS.get(n, n); lv = 80; ins = ''; st = MAXS[n]
        for y in r:
            if y.isdigit(): lv = int(y)
            elif y.endswith('★'): st = int(y[0])
            else: ins = y
        cs.append(card(IDS[n], st, lv, ins_id(ins)))
    nm = [G.NAME[c['id']] for c in cs]; assert len(set(nm)) == len(nm) <= 8, nm
    for c in cs: assert c['inscription'] not in G.CONFLICT.get((c['id'], c['stars']), ()), (G.NAME[c['id']], G.INS_NAME[c['inscription']])
    return {'cards': cs, 'sid': G.SID[s], 'lvl': 60, 'gate': g, 'level': plv}


def go(T, strs=(('爆破', 3), ('石膚', 3), ('雷暴', 3)), n=60, seed0=1_100_000_000, tag='k', ranks=(1, 2, 3), gates=(3, 5), defend=False, top=60, foes=None):
    F = foes or {r: [real(r, g) for g in gates] for r in ranks}; J, K = [], []
    for nm, t in T.items():
        for s, g in strs:
            a = team(t, s, g)
            for r, us in F.items():
                for u in us: J.append((u, a, 'arena') if defend else (a, u, 'arena')); K.append((nm, s, g, r))
    R = run(J, n, seed0, tag, procs=6); S = {}
    for k, r in zip(K, R):
        w = r['win'] / n * 100; S.setdefault(k[:3], {}).setdefault(k[3], []).append(100 - w if defend else w)
    S = {k: {q: sum(v) / len(v) for q, v in d.items()} for k, d in S.items()}
    pickle.dump(S, open(WORK / (tag + '.pkl'), 'wb'))
    print('均 ｜' + ' '.join('%4s' % r for r in F))
    for k, d in sorted(S.items(), key=lambda x: -sum(x[1].values()))[:top]: print('%3.0f｜%s %s %s%d' % (sum(d.values()) / len(d), ' '.join('%4.0f' % d[r] for r in F), k[0], k[1], k[2]))
    return S
