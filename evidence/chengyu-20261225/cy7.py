"""宴戲曹操困難：cy6 前五名對原隊，全新種子各 1,024 場。"""
from cy6 import *
o=summary('cy6',show=False);o=[r for r in o if r['j']!=0];o.sort(key=lambda r:(-r['wins'],r['left']))
V=[(B,11,4)]+[(r['team'],11,4) for r in o[:5]]
for i in ('无','神速'): cy(i)
run('cy7','176_3',V,96_000_000,1024)
for r in summary('cy7',show=False): print('%.1f%% %d/%d 勝%d 統%d %s'%(100*r['rate'],r['wins'],r['n'],r['anywin'],cost(r['team']),team(r['team'])))
