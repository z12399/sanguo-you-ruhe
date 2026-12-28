"""先用少量場次確認：同一隊互打、進攻先手差距、城牆三種模式都能跑。"""
from pvp import *
if __name__ == '__main__':
    A = proxy(302, 70, 76); B = proxy(304, 70, 76)
    J = [(A, A, 'even'), (B, B, 'even'), (A, B, 'arena'), (B, A, 'arena'), (A, B, 'cross'), (A, B, 'blood')]
    for (a, b, m), r in zip(J, run(J, 60, 910_000_000, 'check')):
        print(m, r)
    print('城牆 76/80/85/90', [WALL[x] for x in (76, 80, 85, 90)], '統率', [CAP[x] for x in (76, 80, 85, 90)])
