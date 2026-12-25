"""宴戲曹操困難：程昱換文鴛第 8 位，1～5★ 神速，新種子各 1,024 場，含「直接拿掉」不適用（條件要 8 張魏國）。"""
import sys;sys.argv=['x','176_3','96','5']
exec(open('cy8.py',encoding='utf8').read().split("if __name__")[0]) if False else None
from cy6 import *
def cys(i,s): return hyp(f'程昱{s}★{i}',B[6],cost=20+(0 if i=='无' else 2),id=166,stars=s,level=70,evolve=5,inscription=0 if i=='无' else NM[i])
r=B[:6]+B[7:]
V=[(B,11,4)]+[(r+[cys('神速',s)],11,4) for s in (1,2,3,4,5)]
run('cy9','176_3',V,98_500_000,1024)
for x in summary('cy9',show=False): print('%.1f%% ±%.1f %d/%d 統%d %s'%(100*x['rate'],196*(x['rate']*(1-x['rate'])/x['n'])**.5,x['wins'],x['n'],cost(x['team']),team(x['team'])[-24:]))
