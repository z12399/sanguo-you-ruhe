"""假設對手（代理，不是真實玩家）。"""
from pvp import *
import json
# 八種常見隊型：闖天關設定檔裡開發者排好的八張隊（五星 S 卡為主、六階銘文為主）
ARCH = {'蜀隊': 205, '魏隊': 203, '吳隊': 206, '群雄呂布': 306, '左慈貂蟬賈詡': 304, '呂綺玲呂布': 310, '諸葛恪陸抗': 312, '諸葛果張仲景': 316}
TIER = {'A 同練度': (70, 76), 'B 高一階': (80, 80), 'C 滿養': (90, 90)}
HIGH = {'七八階諸葛果關索': 318, '七八階司馬徽辛憲英': 320}
TOP = {'魔孟獲魔關羽': 412, '紫虛沙摩柯呂綺玲': 409, '孫魯育徐芸紫虛': 421, '孫魯育張仲景': 403, '鄧艾沮授禰衡': 406, '張溫朱然賀齊': 350}


def opp(gid, lv, plv, gate=3):
    memo = {}
    return lambda s: memo.setdefault(s % 64, proxy(gid, lv, plv, gate, s % 64))


def pool():
    P = {}
    for t, (lv, plv) in TIER.items():
        for k, g in ARCH.items():
            P[t, k] = opp(g, lv, plv)
    for k, g in HIGH.items():
        P['C2 滿養＋七八階銘文', k] = opp(g, 90, 90)
    for k, g in TOP.items():
        P['D 頂級卡', k] = opp(g, 90, 90)
    return P


def squad(items, lv, plv, sname='鼓舞', gate=3):
    """自排的假設對手：滿星、六階銘文、等級 lv。查同名與原生衝突表。"""
    cs = []; ids = {v: k for k, v in reversed(G.NAME.items())}
    for n, i in items:
        c = ids[n]; star = int(G.CARD[c].get('maxstar')); ins = G.INS_BY_NAME[i]
        assert ins not in G.CONFLICT.get((c, star), ()), (n, i)
        cs.append(card(c, star, lv, ins))
    assert len({c['id'] for c in cs}) == len(cs) <= 8
    return {'cards': cs, 'sid': G.SID[sname], 'lvl': 60, 'gate': gate, 'level': plv}

