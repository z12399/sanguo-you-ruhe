"""進攻隊調整：以『沙摩柯＋于吉＋陳武』為底，換一兩張機制卡，專打同套強隊與難打隊型。"""
from s3 import *
ZHE = '張郃 神速'
C4 = {
    '底：于吉陳武沙摩柯＋甄姬': [YJ, CW, MO, JY, DX, ZC, XS, ZJ],
    '甄姬→鮑三娘（鎮魂沉默）': [YJ, CW, MO, JY, DX, ZC, XS, BS],
    '甄姬→張郃（鎮魂）': [YJ, CW, MO, JY, DX, ZC, XS, ZHE],
    '甄姬→荀彧': [YJ, CW, MO, JY, DX, ZC, XS, XY],
    '甄姬→呂布': [YJ, CW, MO, JY, DX, ZC, XS, LB],
    '董襲→王越': [YJ, CW, MO, JY, WANGY, ZC, XS, BS],
    '鞠義→王越': [YJ, CW, MO, WANGY, DX, ZC, XS, BS],
    '徐庶→王越': [YJ, CW, MO, JY, DX, ZC, WANGY, BS],
    '陳武先手': [CW, YJ, MO, JY, DX, ZC, XS, ZJ],
    '沙摩柯先手': [MO, YJ, CW, JY, DX, ZC, XS, ZJ],
    '備用于吉＋王越': [YJ1, CW, MO, JY, DX, ZC, XS, WANGY],
    '童淵龐德＋于吉陳武': [YJ, CW, TY, PD, JY, ZC, XS, BS],
    '王越核心（對照）': MECH['沙摩柯核心＋王越'],
}


def hard():
    H = {}
    for n, i in MIRROR.items():
        for lab, st, lv, plv in (('同', 0, 70, 76), ('80', 1, 80, 80), ('90', 1, 90, 90)):
            H['同套強隊', n + lab] = mirror(i, st, lv, plv)
    for lv in (80, 90):
        for k in ('呂綺玲呂布', '左慈貂蟬賈詡', '諸葛果張仲景'): H['難打隊型', k + str(lv)] = opp(ARCH[k], lv, lv)
    H['難打隊型', '司馬徽辛憲英90'] = opp(320, 90, 90)
    for c in ('黃舞蝶', '魔*關羽', '孫魯育', '徐芸', '禰衡', '張仲景', '紫虛'):
        H['普通隊＋一張頂級', c] = swap(306, 3, c, 80, 80)
    for k in ('蜀隊', '魏隊', '吳隊', '諸葛恪陸抗'): H['普通隊 80', k] = opp(ARCH[k], 80, 80)
    return H


def go(T, strs, N, seed, tag, mode='cross', H=None):
    H = H or hard(); J, K = [], []
    for nm, t in T.items():
        for s, g in strs:
            try: a = mine('／'.join(t), s, g)
            except ValueError as e: print('略過', nm, e); break
            for k, u in H.items(): J.append((a, u, mode)); K.append((nm, s, g, *k))
    print(len(J) * N, '場', flush=True); R = run(J, N, seed, tag, procs=6); pickle.dump((K, R), open(WORK / (tag + '.pkl'), 'wb'))
    S = {}
    for k, r in zip(K, R): S.setdefault(k[:4], []).append(r['win'] / N * 100)
    table(S, list(dict.fromkeys(k[0] for k in H)))
    return K, R


if __name__ == '__main__':
    go(C4, [('鼓舞', 3), ('復生', 4)], 16, 916_000_000, 's4')
