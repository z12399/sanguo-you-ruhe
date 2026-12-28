"""魔董卓：現有卡定型隊大樣本，以及花資源後能不能秒（宋朝補刀、80 級、銳兵、飛軍…）。"""
from dz5 import *
R2=lambda w,rk:next(int(e.get('id')) for e in ET.parse(X/'Rune.xml').iter('Rune') if e.get('id') and SK.get(int(e.get('id')),'').startswith(w) and e.get('rare')==str(rk))
print('銳兵',[(e.get('id'),SK.get(int(e.get('id'))),e.get('rare')) for e in ET.parse(X/'Rune.xml').iter('Rune') if e.get('id') and SK.get(int(e.get('id')),'')[:2] in ('锐兵','速行','灭群')])
h('S銳',188,'补刀',80,evolve=7,rune=R2('锐兵',2)); h('J5',213,None,80,stars=5); h('N5',210,'飞军',evolve=6,stars=5)
B2=[94,188,143,213,210,189,211]; f=lambda **k:r(**k)
T=[('現有卡 A（王越→南華）',B),('現有卡 B（南華→王越）',B2)]
G=[('補刀80＋飛軍',f(p1='S补80',p5='N飞')),('補刀80銳兵＋飛軍',f(p1='S銳',p5='N飞')),('補刀80銳兵',f(p1='S銳')),('龐德5★',f(p3='J5')),('補刀80銳兵＋飛軍＋龐德5★',f(p1='S銳',p5='N飞',p3='J5')),('補刀80銳兵＋南華5★飛軍＋龐德5★',f(p1='S銳',p5='N5',p3='J5'))]
def pr(tag,T,n,b):
    for (m,_),q in zip(T,ev(tag,[(a,8,5) for _,a in T],b,n)): print('%-26s 平均%.0f萬 最高%.0f萬 秒%d/%d'%(m,q['m']/1e4,q['mx']/1e4,q['w'],n),flush=True)
pr('dz6a',T,2048,1030000000); pr('dz6b',G,192,1040000000)
