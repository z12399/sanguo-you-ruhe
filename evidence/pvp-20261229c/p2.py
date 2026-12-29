from pcx import *
from d2 import P
if __name__ == '__main__':
    J = []; L = list(P.items())
    for i, (a, x) in enumerate(L):
        for k in (1, 2, 4):
            b, y = L[(i + k) % len(L)]
            J.append((a + '→' + b, team(x, '鼓舞', 3), team(y, '鼓舞', 3), '選卡'))
    pc(J, 1)
