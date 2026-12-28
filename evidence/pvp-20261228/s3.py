"""危險卡：普通隊（80 級）換上一張 5 星 80 級的可疑卡，看我方勝率掉多少。另測對手用同一套強隊（鏡像）。"""
from s2 import *
A = {'王越隊': ('沙摩柯核心＋王越', '鼓舞', 3), '陳武隊': ('沙摩柯于吉陳武', '鼓舞', 3)}
DANGER = ['呂綺玲', '魔*王越', '貂蟬', '張仲景', '孫魯育', '紫虛', '徐芸', '魔*孟獲', '魔*關羽', '沮授', '禰衡', '張寧', '鄧艾', '張溫', '朱然', '黃舞蝶',
          '司馬徽', '辛憲英', '卑彌呼', '賀齊', '凌操', '左慈', '賈詡', '甄姬', '曹仁', '于吉', '沙摩柯', '童淵', '龐德', '陸抗', '荀彧', '王平', '諸葛果', '南華']
ID = {v: k for k, v in reversed(G.NAME.items())}
BASE = {'蜀隊': (205, 2), '群雄呂布隊': (306, 3)}  # 換掉第幾格（換掉中段的普通卡）
MIRROR = {'沙摩柯于吉陳武': OLD['沙摩柯于吉陳武'], '沙摩柯核心＋王越': MECH['沙摩柯核心＋王越'], '童淵王越龐德': OLD['童淵王越龐德']}


def swap(gid, slot, name, lv, plv):
    memo = {}

    def f(s):
        q = s % 64
        if q not in memo:
            t = proxy(gid, lv, plv, 3, q); c = ID[name]; keep = [x for i, x in enumerate(t['cards']) if x['id'] != c]
            if len(keep) == len(t['cards']): keep.pop(slot)
            bad = G.CONFLICT.get((c, 5), ()); ins = next(G.INS_BY_NAME[i] for i in ('神速', '豪氣', '天罡', '重生', '悟法') if G.INS_BY_NAME[i] not in bad)
            keep.insert(slot, card(c, int(G.CARD[c].get('maxstar')), lv, ins)); memo[q] = dict(t, cards=keep)
        return memo[q]
    return f


def mirror(items, star, lv, plv, sname='鼓舞', gate=3):
    """對手用我方同一套卡與銘文；star=0 表示星級照我方現況。"""
    m = mine('／'.join(items), sname, gate, plv)
    cs = [card(c['id'], c['stars'] if not star or c['level'] == 1 else int(G.CARD[c['id']].get('maxstar')), lv if c['level'] > 1 else 1, c['inscription']) for c in m['cards']]
    return dict(m, cards=cs)


if __name__ == '__main__':
    N = 30; J, K = [], []
    for an, (t, s, g) in A.items():
        a = mine('／'.join({**OLD, **MECH}[t]), s, g)
        for b, (gid, slot) in BASE.items():
            J.append((a, opp(gid, 80, 80), 'cross')); K.append(('不換', an, b))
            for c in DANGER:
                J.append((a, swap(gid, slot, c, 80, 80), 'cross')); K.append((c, an, b))
        for mn, items in MIRROR.items():
            for lab, star, lv, plv in (('同星同級', 0, 70, 76), ('滿星 80 級', 1, 80, 80), ('滿星 90 級', 1, 90, 90)):
                J.append((a, mirror(items, star, lv, plv), 'cross')); K.append(('鏡像 ' + mn, an, lab))
    print(len(J) * N, '場', flush=True); R = run(J, N, 915_000_000, 's3', procs=6)
    pickle.dump((K, R), open(WORK / 's3.pkl', 'wb')); T = {}
    for k, r in zip(K, R):
        T.setdefault(k[0], []).append(r['win'] / N * 100)
    print([k[1:] for k in K if k[0] == '不換'])
    for k, v in sorted(T.items(), key=lambda x: sum(x[1]) / len(x[1])):
        print('%5.1f' % (sum(v) / len(v)), k, ' '.join('%.0f' % x for x in v))
