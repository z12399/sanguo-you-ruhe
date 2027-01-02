import sys;sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/ev0102')
from ev import *
B=['左慈 幻化!','王平 補刀','陳宮 祝福4 @60','大喬 推拿3 @60','甄姬 悟法!','諸葛恪 鬥魂!'];S=('援兵',5)
tw=opencc.OpenCC('s2t').convert
V=[('現',B,S)]
for n,v in INS.items():
    if IR[v]>=4:
        x='王平 '+n
        if mk(x): V.append((f'{IR[v]}階 {tw(n)}',[B[0],x]+B[2:],S))
print(len(V));show(run('六',V,16,33000000),16)
