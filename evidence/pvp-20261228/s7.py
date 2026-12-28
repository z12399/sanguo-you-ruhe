"""(1) 魔孟獲有沒有解；(2) 限定模式第二版；都用復生 3／5 與鼓舞 3。"""
from s6 import *
from lim import opps
MENG = {
    '乙': T2,
    '乙 徐庶→李儒（護牆）': [MO, YJ, JY, DX, ZC, WANGY, LR],
    '乙 徐庶→賈詡（重傷）': [MO, YJ, JY, DX, ZC, WANGY, JX],
    '乙 徐庶→鮑三娘（鎮魂）': [MO, YJ, JY, DX, ZC, WANGY, BS],
    '李儒賈詡': [MO, YJ, LR, DX, ZC, JX, JY],
    '李儒鮑三娘賈詡': [MO, YJ, LR, DX, ZC, JX, BS],
    '李儒張郃王越': [MO, YJ, LR, DX, ZC, WANGY, ZHE],
    '甲 甄姬→李儒': [YJ, CW, MO, JY, DX, ZC, XS, LR],
}
LIM2 = {
    '魏': [[ZC, '張郃 神速', '曹衝 藍瞳', XY, JX, ZJ, '郭嘉 花魂', '辛憲英 自愈5'], [XY, ZC, '張郃 神速', ZJ, WY, JX, '曹衝 藍瞳']],
    '蜀': [[XS, BS, '諸葛果 推拿5', '王平 補刀', '法正 藍瞳', '司馬徽 城主', '關索 假死3', '夏侯涓 天罡'], [XS, '諸葛果 推拿5', '司馬徽 城主', '王平 補刀', '關羽 戰意', '張飛 豪氣', '陳到 神速']],
    '吳': [[YJ, CW, DX, '諸葛恪 鬥魂', '陸抗 悟法', '魯肅 蜀緣', '孫尚香 明王', '太史慈 豪氣'], [YJ, CW, DX, '周瑜 爆破5', '陸抗 悟法', '小喬 神速', '孫尚香 明王', '諸葛恪 鬥魂']],
    '群': [[MO, JY, WANGY, NH, PD, LR, '貂蟬 悟法'], [MO, JY, '王越 補刀' if False else WANGY, NH, '孟優 淨化5', '華佗 冥陣', '董白 明王']],
    '巾幗': [[ZJ, '董白 明王', '貂蟬 悟法', '諸葛果 推拿5', BS, '孫尚香 明王', '小喬 神速', '辛憲英 自愈5'], ['諸葛果 推拿5', ZJ, '董白 明王', BS, '王異 推拿5', '孫尚香 明王', '小喬 神速', '辛憲英 自愈5']],
    'A 卡以下': [[CW, '盧植 幻化', BS, '曹衝 藍瞳', '華雄 豪氣', '夏侯涓 天罡', '王桃 神速', '王悅 豪氣'], ['盧植 幻化', '蔡瑁 麒麟', CW, BS, '曹衝 藍瞳', '華雄 豪氣', '夏侯涓 天罡', '青州兵 貪婪', ]],
}
if __name__ == '__main__':
    H = {('魔孟獲', b): swap(g, s, '魔*孟獲', lv, lv) for b, (g, s) in BASE.items() for lv in (80,)}
    go(MENG, [('復生', 3), ('石膚', 3), ('淨化', 3), ('鼓舞', 3)], 30, 919_000_000, 's7m', H=H)
    N = 24; J, K = [], []
    for m, ts in LIM2.items():
        for i, t in enumerate([LIMIT[m]] + ts):
            for s, g in (('復生', 3), ('復生', 5), ('鼓舞', 3), ('雷暴', 3)):
                try: a = mine('／'.join(t), s, g)
                except ValueError as e: print('略過', m, i, e); break
                for tier, u in opps(m): J.append((a, u, 'cross')); K.append((m, '第%d版' % i, s + str(g), tier))
    print(len(J) * N); R = run(J, N, 919_500_000, 's7l', procs=6); S = {}
    for k, r in zip(K, R): S.setdefault(k, []).append(r['win'] / N * 100)
    table(S, list(TIER))
