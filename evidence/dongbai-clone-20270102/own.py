"""evo.py 組別 代數：固定 左慈＋王平（恪組再固定諸葛恪），其餘用持有卡演化。種子每代更換。"""
import sys;sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/ev0102')
from ev import *
arm='x'
WT='E:/sanguo-you-ruhe/.claude/worktrees/zen-kepler-22f365/'
OWN={};bad=set()
for l in open(WT+'docs/owned-now.md',encoding='utf8'):
    c=[x.strip() for x in l.strip().strip('|').split('|')]
    if len(c)==6 and c[1].isdigit() and c[2].isdigit() and int(c[2])>=60:
        t=f"{c[0]} {c[4] if c[4] not in('無','—','-','') else ''} @{c[2]} *{c[1]}"
        try:
            if nz(c[0])!='马腾' and mk(t): OWN.setdefault(nz(c[0]),set()).add(t)
        except KeyError as e: bad.add(str(e))
OWN['左慈']|={'左慈 血咒4 @1 *1'};OWN['王平']|={'王平 麒麟!'}
ALL_=sorted({x for v in OWN.values() for x in v});N=lambda t:nz(t.split()[0])
if 0: print(len(ALL_),bad,sorted(OWN));raise SystemExit
