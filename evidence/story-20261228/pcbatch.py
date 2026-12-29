"""電腦端批次：python pcbatch.py 隊伍檔(每行一隊) 種子起 每隊場數 工人編號/工人數"""
from pcdz import *
if __name__=='__main__':
    L=[l.strip() for l in open(A[0],encoding='utf8') if l.strip()]; s0,n=int(A[1]),int(A[2]); i,m=map(int,A[3].split('/')); J=[(l,s) for s in range(s0,s0+n) for l in L][i::m]; b=engine(); cold=b.checkpoint()
    for k,(l,s) in enumerate(J):
        if k:
            b.restore(cold)
            for z in (b.skill_emissions,b.damage_entries,b.strategy_emissions): z.clear()
        print(L.index(l),play(b,json.loads(l),s),flush=True)
