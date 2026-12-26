"""週日邪神複驗：王平 5★，孫尚香第 1 位對第 2 位，新種子。用法 rw2.py 場數"""
import sys
_N=sys.argv[1]; sys.argv=['x','none','1101',_N]
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/rw1.py',encoding='utf8').read())
N=int(_N);C=[B[1],B[0]]+B[2:]
for s,g in ((sid,3),(SIDN['爆破'],5),(sid,4)):
    SC[t]=(tpl,s,g,b);R=go(f'rwv{s}_{g}',t,[B,C],N,115_000_000)
    n={v:k_ for k_,v in SIDN.items()}[s]
    for lab,(_,v,_) in zip(('孫尚香第 1','王平第 1、孫尚香第 2'),R): print(f'{n}第{g}回合起',line(lab,v),flush=True)
    d=[j-i for i,j in zip(R[0][1],R[1][1])];print(f'  成對差 {statistics.mean(d)/1e4:+.1f} 萬 ±{1.96*statistics.stdev(d)/len(d)**.5/1e4:.1f}',flush=True)
