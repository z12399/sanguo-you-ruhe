from pcx import *
from d1 import W, ME
if __name__ == '__main__':
    J = []
    for m, d in W.items():
        x = list(d.values())[0]
        J += [(m + ' 我攻', team(ME[m], '復生', 3), team(x, '鼓舞', 3), m), (m + ' 我守', team(x, '鼓舞', 3), team(ME[m], '復生', 4), m)]
    pc(J, 2)
