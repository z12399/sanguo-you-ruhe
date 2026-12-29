"""跨服競技：任意卡的隊伍寫法、兩邊對打、換算每場積分。
隊伍寫法 '徐芸.神速 曹彰.麒麟.80 …'（卡.銘文.等級.N★，預設滿星 80 級）；我方現有卡用 '@沙摩柯 冥陣／…'（同 guild_instance.team）。
積分＝程式裡的算式：贏在第 t 回合（t<20）得 25-t，之後 5，輸 0；積分差加成不算。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pvp-20261228'))
_a, sys.argv = sys.argv, sys.argv[:1]
from pvp import *
import pickle
sys.argv = _a
ID = {}
for _i, _n in sorted(G.NAME.items()):
    if _i < 300: ID.setdefault(_n.replace('*', ''), _i)
ALIAS = {'曹沖': '曹衝', '文醜': '文丑', '關平': '關平'}
FORCE = {i: '魏蜀吳群'[int(c.get('shili'))] if c.get('shili') in tuple('0123') else '?' for i, c in G.CARD.items()}
FEM = {i: c.get('Female') == '1' for i, c in G.CARD.items()}


def cost(c):
    r = G.INS_RARE.get(c['inscription'], 0); return int(G.CARD[c['id']].get('cost')) + (G.INS_COST[r - 1] if r else 0)


def team(t, s, g, plv=83, lv=80):
    if t.startswith('@'): return mine(t[1:], s, g)
    cs = []
    for x in t.split():
        n, *r = x.split('.'); i = ID[ALIAS.get(n, n)]; st = int(G.CARD[i].get('maxstar')); l = lv; ins = 0
        for y in r:
            if y.isdigit(): l = int(y)
            elif y.endswith('★'): st = int(y[0])
            else: ins = G.INS_BY_NAME[y]
        cs.append(card(i, st, l, ins))
        assert ins not in G.CONFLICT.get((i, st), ()), x
    assert len({c['id'] for c in cs}) == len(cs) <= 8, t
    k = sum(map(cost, cs)); assert k <= CAP[plv], (k, CAP[plv], t)
    return {'cards': cs, 'sid': G.SID[s], 'lvl': 60, 'gate': g, 'level': plv, 'cost': k}


def legal(t, mode):
    ok = {'魏': lambda i: FORCE[i] == '魏', '蜀': lambda i: FORCE[i] == '蜀', '吳': lambda i: FORCE[i] == '吳', '群': lambda i: FORCE[i] == '群',
          '巾幗': lambda i: FEM[i], '男子': lambda i: not FEM[i], '選卡': lambda i: i in POOL, '血戰': lambda i: True}[mode]
    for c in t['cards']: assert ok(c['id']), (mode, G.NAME[c['id']])
    return t


_t = open('E:/sanguo-you-ruhe/outputs/live-config-20261228/config/CardPool.xml', encoding='utf-8').read(); _t = _t[_t.index('<EntireCompete type="0">'):]
POOL = {int(x) for x in re.findall(r'<Card id="(\d+)"', _t[:_t.index('</EntireCompete>')])}


def fight(jobs, n, seed0, tag, procs=6):
    """jobs=[(鍵, 進攻, 防守, 模式)]；回傳 {鍵: (進攻勝率%, 每場積分, 勝場平均回合, 超時%)}，同鍵平均。"""
    run([(a, u, 'blood' if m == '血戰' else 'cross') for _, a, u, m in jobs], n, seed0, tag, procs)
    A = [[0, 0, 0, 0] for _ in jobs]
    for l in open(WORK / ('pvp_' + tag) / 'result.jsonl', encoding='utf-8', errors='ignore'):
        if l[0] != '{': continue
        o = json.loads(l); a = A[o['index'] // n]; w = o['down_win']; t = o['ui_round']
        a[0] += w; a[1] += w * (25 - t if t < 20 else 5); a[2] += w * t; a[3] += o['time_over']
    S = {}
    for (k, *_), a in zip(jobs, A): S.setdefault(k, []).append(a)
    R = {k: (100 * sum(a[0] for a in v) / n / len(v), sum(a[1] for a in v) / n / len(v), sum(a[2] for a in v) / max(1, sum(a[0] for a in v)), 100 * sum(a[3] for a in v) / n / len(v)) for k, v in S.items()}
    pickle.dump(R, open(WORK / (tag + '.pkl'), 'wb')); return R
