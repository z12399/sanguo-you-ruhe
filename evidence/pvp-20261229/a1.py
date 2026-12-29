"""第一輪：每條連動鏈一隊，看哪個引擎在 A 卡模式能贏。只升級到 70，不換銘文。"""
from acard import *
LZ, CW, CWC, BS = '盧植 幻化', '陳武 神速', '陳武 城主 ~70', '鮑三娘 緩速'
ZR, ZZ, XD, ZB = '張讓 花魂 ~70', '趙忠 ~70', '漢獻帝 ~70', '張寶 雷咒4 ~70'
CC, YJ, CZ, ZH, WYJ = '曹衝 藍瞳', '于禁 體魄5', '曹真 ~70', '鍾會 ~70', '王元姬 符甲3 ~70'
HX, WYUE, WT, XHJ, QZ = '華雄 豪氣', '王悅 豪氣', '王桃 神速', '夏侯涓 天罡', '青州兵 貪婪'
LT, JQ, ZZhao, ZGJ, BLS = '凌統 4★ ~70', '蔣欽 ~70', '張昭 緩速 ~70', '諸葛瑾 花魂 ~70', '步練師 4★ ~70'
ML, PF, KR, CM, XHB = '馬良 ~70', '潘鳳 還魂 ~70', '孔融 自愈4 ~70', '蔡瑁 麒麟 ~70', '夏侯霸'
T = {
    '第一版': [LZ, CW, BS, CC, HX, YJ, XHJ, WT],
    '毒陣': [XD, LZ, ZR, ZZ, ZB, CW, BS, LT],
    '毒陣無張寶＋曹沖': [XD, LZ, ZR, ZZ, CC, CW, BS, LT],
    '毒＋弱點': [CW, ZR, ZZ, LT, JQ, XD, BS, LZ],
    '魏成長': [CC, YJ, CZ, ZH, WYJ, QZ, XHB, CM],
    '魏成長＋王悅': [CC, YJ, CZ, ZH, WYJ, WYUE, CW, BS],
    '魏成長＋張讓': [CC, YJ, CZ, ZH, WYJ, ZR, CW, BS],
    '吳弱點': [CW, LT, JQ, BLS, ZZhao, ZGJ, ZR, BS],
    '召喚': [ML, CZ, BLS, ZR, ZGJ, CW, BS, LZ],
    '王悅複製': [WT, CC, LZ, WYUE, HX, CW, BS, ZR],
    '張讓復活': [CC, LZ, ZR, ZGJ, PF, CW, BS, XD],
}
T = {k: '／'.join(v) for k, v in T.items()}
STR = [('鼓舞', 3), ('復生', 3), ('雷暴', 3), ('毀滅', 3), ('援兵', 3), ('淨化', 3)]
if __name__ == '__main__':
    go(T, STR, 16, 930_000_000, 'a1', show=66)
