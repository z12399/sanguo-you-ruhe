"""週六魔曹植：5★ 程昱找格子，三輪淘汰。用法 sg10.py 場景 起始種子"""
import sys;_t=sys.argv[1];NORUN=1;sys.argv=['x']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/sg8.py',encoding='utf8').read())
t=_t;b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b)
A=[];L=[]
for lv in (1,30,50,60):
    for ins in ('無','神速','冥陣'):
        j=cyl(0 if ins=='無' else insid[norm(ins)],5,lv)
        for q in range(len(b)):
            if t2s(nmi(b[q])) in('宋朝','于吉','甄姬') : continue
            r=b[:q]+b[q+1:]
            for p in range(1,len(r)+1):
                a=r[:p]+[j]+r[p:]
                if valid(a): A.append(a);L.append(f'Lv{lv}{ins} 換{nmi(b[q])}→{p+1}')
print(len(A),flush=True)
def rnd(tag,AA,LL,n,s0):
    R=go(f'g10{t}{tag}',t,[b]+AA,n,s0);m=[statistics.mean(v) for _,v,_ in R];e=[196*statistics.stdev(v)/len(v)**.5/m[0] for _,v,_ in R]
    z=sorted(zip(m[1:],LL,AA,e[1:]),key=lambda x:-x[0]);print(f'## {t} {tag} n={n} 原隊 {m[0]/1e4:.0f}｜'+'｜'.join(f'{100*(x/m[0]-1):+.0f}±{d:.0f}% {la}' for x,la,_,d in z[:8]),flush=True);return z
z=rnd('a',A,L,24,140_000_000)
z=rnd('b',[x[2] for x in z[:24]],[x[1] for x in z[:24]],150,141_000_000)
z=rnd('c',[x[2] for x in z[:4]],[x[1] for x in z[:4]],600,142_000_000)
