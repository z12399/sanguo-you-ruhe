"""今天就能打的版本：等級、銘文全照現況（曹真 29 級 體魄2、鍾會 1 級、張讓 50 級），或把曹真換掉。"""
from a8 import *
NOW = dict(zr='張讓 花魂', zh='鍾會', cz='曹真')
D = {
    '現況直接上': order(L(**NOW), FO),
    '現況 曹真→盧植（最後）': [YJ, CCD, ZH.replace(' ~70', ''), WYUE, '張讓 花魂', CW, BS, LZ],
    '現況 曹真→盧植（第1）': [LZ, YJ, CCD, '鍾會', WYUE, '張讓 花魂', CW, BS],
    '現況 曹真→夏侯霸': ['夏侯霸', YJ, CCD, '鍾會', WYUE, '張讓 花魂', CW, BS],
    '現況 曹真→青州兵': [QZ, YJ, CCD, '鍾會', WYUE, '張讓 花魂', CW, BS],
    '定稿': FIN,
}
if __name__ == '__main__':
    go({k: '／'.join(v) for k, v in D.items()}, [('雷暴', 3), ('淨化', 5)], 40, 943_000_000, 'a9', show=30)
    print('統率', mine('／'.join(FIN), '雷暴', 3)['cost'])
