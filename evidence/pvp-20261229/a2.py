"""第二輪：魏成長＋張讓 逐張拿掉；對手分開看。"""
from a1 import *
B = [CC, YJ, CZ, ZH, WYJ, ZR, CW, BS]
if __name__ == '__main__':
    D = {'全隊': B}
    for i, c in enumerate(B): D['少 ' + c.split()[0]] = B[:i] + B[i + 1:]
    D |= {'張讓移第1': [ZR] + [c for c in B if c != ZR], '張讓移第3': [CC, YJ, ZR, CZ, ZH, WYJ, CW, BS], '鮑三娘移第1': [BS] + B[:-1], '陳武移第1': [CW] + [c for c in B if c != CW],
          '曹真移第1': [CZ, CC, YJ, ZH, WYJ, ZR, CW, BS], '于禁移第5': [CC, CZ, ZH, WYJ, YJ, ZR, CW, BS]}
    D = {k: '／'.join(v) for k, v in D.items()}
    go(D, [('雷暴', 3), ('復生', 3), ('淨化', 3)], 24, 931_000_000, 'a2', tiers='AB', show=60)
