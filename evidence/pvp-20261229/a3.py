"""第三輪：曹真第 1 的底子上，換王元姬、陳武、鍾會那三格。理由寫在隊名。"""
from a1 import *
XHY, XHD = '夏侯淵 ~70', '夏侯惇 4★ ~70'
D = {
    '底': [CZ, CC, YJ, ZH, WYJ, ZR, CW, BS],
    '王元姬→盧植 第5（免疫＋複製）': [CZ, CC, YJ, ZH, LZ, ZR, CW, BS],
    '王元姬→盧植 第8': [CZ, CC, YJ, ZH, ZR, CW, BS, LZ],
    '陳武→盧植 第8': [CZ, CC, YJ, ZH, WYJ, ZR, BS, LZ],
    '陳武→盧植 第4': [CZ, CC, YJ, LZ, ZH, WYJ, ZR, BS],
    '王元姬→青州兵（6000法傷）': [CZ, CC, YJ, ZH, QZ, ZR, CW, BS],
    '王元姬→夏侯霸（高攻）': [CZ, CC, YJ, ZH, XHB, ZR, CW, BS],
    '王元姬→夏侯淵': [CZ, CC, YJ, ZH, XHY, ZR, CW, BS],
    '王元姬→王悅（複製＋群吸）': [CZ, CC, YJ, ZH, ZR, CW, BS, WYUE],
    '王元姬→趙忠（亂國）': [CZ, CC, YJ, ZH, ZR, ZZ, CW, BS],
    '王元姬陳武→盧植漢獻帝（群三人沉默）': [CZ, CC, YJ, ZH, ZR, LZ, XD, BS],
    '陳武→王桃（盾＋加攻）': [CZ, CC, YJ, WT, ZH, WYJ, ZR, BS],
    '王元姬→凌統（豪氣＋弱點）': [CZ, CC, YJ, ZH, ZR, LT, CW, BS],
    '王元姬陳武→盧植趙忠': [CZ, CC, YJ, ZH, ZR, ZZ, BS, LZ],
    '王元姬陳武→盧植王悅': [CZ, CC, YJ, ZH, ZR, BS, LZ, WYUE],
}
D = {k: '／'.join(v) for k, v in D.items()}
if __name__ == '__main__':
    go(D, [('雷暴', 3), ('復生', 3), ('淨化', 3)], 20, 932_000_000, 'a3', show=60)
