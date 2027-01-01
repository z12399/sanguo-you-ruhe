"""zc1.py 場景：週五左慈 1～5★ 血咒4 Lv1 與其他等級，同種子比較；鞠義用現在的 70 級"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
import pickle,copy
def _cp(c,**kw):
    c=copy.copy(c);c.update(kw);return c
t=ARG[0];n=int(ARG[1]);start=int(ARG[2])
_ww=json.load(open(OUTD+('sw-fin04.json' if t=='1004' else 'sw-fin14.json'),encoding='utf8'))[0]
a=[x[0] for x in _ww['team']];cards[224]['card'].update(level=70,hp=0.,attack=0.)
q=a.index(197);V=[('1★1 現用',a)]
def mk(j,st,lv):
    i=93000000+j;cards[i]=dict(cards[197],card=_cp(k(197),stars=st,level=lv,hp=0.,attack=0.));return a[:q]+[i]+a[q+1:]
for j,(st,lv) in enumerate([(1,1),(2,1),(3,1),(4,1),(5,1),(5,20),(5,40),(5,70)]): V.append((f'{st}★{lv}'+(' 對照' if j==0 else ''),mk(j,st,lv)))
for nme,ins in (('幻化!','5★70 幻化!（已有）'),('推拿5','1★70 推拿5（已有）')):
    i=[i for i in cards if i<400 and k(i)['id']==k(197)['id'] and full(i).endswith(nme)]
    if i: V.append((ins,a[:q]+[i[0]]+a[q+1:]))
for s,x in V: print(s,' '.join(full(i) for i in x),sum(cards[i]['cost'] for i in x),flush=True)
if n:
    R=sim(f'zc_{t}_{start}',t,[x for _,x in V],n,start,_ww['sid'],_ww['gate']);m=mult(t,a)
    b=R[0];pickle.dump((V,R,m),open(OUTD+f'zc_{t}_{start}.pkl','wb'))
    for (s,_),v in zip(V,R):
        z=sorted(v);d=[x-y for x,y in zip(v,b)];M=statistics.mean(b)
        print(f"{s:16s} {statistics.mean(v)*m/100:9.0f}分 差{statistics.mean(d)/M*100:+6.1f}% ±{1.96*statistics.stdev(d)/len(d)**.5/M*100:.1f} P10 {z[len(z)//10]*m/100:.0f} 中位 {z[len(z)//2]*m/100:.0f} P90 {z[len(z)*9//10]*m/100:.0f}",flush=True)
