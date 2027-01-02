import sys;sys.path.insert(0,'outputs/th31')
from gi_main import *
B=['王越 重生5','辛憲英 自愈5','陳武 神速','孫匡 傳送','龐德 幻化','宋朝 豪氣','甄姬 悟法','南華 豪氣']
def v(d): return '／'.join(d.get(x.split()[0],x) for x in B)
V=[('現用',{})]+[(f'辛憲英{s}★',{'辛憲英':f'辛憲英 自愈5 ^{s}'}) for s in (4,5)]+[('辛憲英5★ 神速',{'辛憲英':'辛憲英 自愈5 +神速 ^5'})]+[(f'南華{s}★',{'南華':f'南華 豪氣 ^{s}'}) for s in (2,3,4)]+[('南華5★ 神速',{'南華':'南華 豪氣 +神速 ^5'}),('南華5★ 推拿5',{'南華':'南華 推拿5 ^5'})]+[(f'龐德{s}★',{'龐德':f'龐德 幻化 ^{s}'}) for s in (2,3,4,5)]
n=int(sys.argv[1]);show(run('hhbqgst'+str(time.time_ns())[-6:],[(a,'g6',v(d),'復生',4) for a,d in V],n,731000000),sort=False)
