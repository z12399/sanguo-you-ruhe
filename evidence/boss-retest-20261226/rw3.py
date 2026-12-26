"""週日邪神：以「王平第 1、孫尚香第 2」為底，再掃一輪換位。用法 rw3.py 場數"""
import sys
_N=sys.argv[1]; sys.argv=['x','none','1101',_N]
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/rw1.py',encoding='utf8').read())
N=int(_N);C=[B[1],B[0]]+B[2:];G=[('新順序',C)]
for i in range(5):
    for h in range(6):
        a=C[:];x=a.pop(i);a.insert(h,x)
        if a not in [y for _,y in G]: G.append((f'{nmi(x)} {i+1}→{h+1}',a))
W='move2';show('m2',{(sid,gate):G},117_000_000)
