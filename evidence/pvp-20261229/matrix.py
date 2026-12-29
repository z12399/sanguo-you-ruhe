import sys
from real import *
# 真實隊伍互打：列＝進攻，欄＝防守；兵法起始回合假設第 3 回合
D=[1,2,3,4,5,6,7,9]; A=[1,2,3,4,5,6,7,9,12,16]; n=40
J=[(real(a),real(d),'arena') for a in A for d in D]; R=run(J,n,953_000_000,'r4',procs=6); k=0
print('進攻＼防守 '+' '.join('%3d'%d for d in D))
for a in A: print('%5d      '%a+' '.join('%3.0f'%(R[k+i]['win']/n*100) for i in range(len(D)))); k+=len(D)
