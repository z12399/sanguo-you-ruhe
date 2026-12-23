from w4 import *
m=sys.argv[1]
D7=hyp('董70',220,level=70); DH=hyp('董70幻',220,23,level=70,inscription=2241); SM=hyp('司70',175,level=70); YS=hyp('袁70',100,level=70)
print(C(220)['cost'],C(229)['cost'])
Y=[5,145,191,213,220,229,100,175]
sub=lambda t,**k:[{'d':220,'s':175,'y':100}and ({220:k.get('d',220),175:k.get('s',175),100:k.get('y',100)}.get(x,x)) for x in t]
if m=='v': V=[(B,3,3),(Y,3,3)]; tag,s0,n='w9v',71900000,2048
else:
    V=[]
    for T in (B,Y):
        V+=[(T,3,3),(sub(T,d=D7),3,3),(sub(T,s=SM),3,3),(sub(T,y=YS),3,3),(sub(T,d=D7,s=SM,y=YS),3,3)]
        V+=[(sub(T,d=DH),s,3) for s in (3,11)]
    five=[145,191,213,DH,175,229,100]
    V+=[(five+[187],11,3),(five+[187],3,3),([5]+five,3,3),([5]+five,11,3)]
    V=[v for v in V if valid(K,v[0])]; tag,s0,n='w9u',71500000,384
run(tag,K,V,s0,n)
for r in summary(tag,show=False): print('  %4.1f%%±%.1f 破牆%.0f%% 回%.1f 兵%d 統%d %s'%(100*r['rate'],100*r['ci'],100*r['wallbreak']/r['n'],r['rnd'],r['sid'],cost(r['team']),team(r['team'])))
