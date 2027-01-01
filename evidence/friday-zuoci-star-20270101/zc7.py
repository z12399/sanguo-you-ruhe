"""zc7.py 場景：5★ 左慈的等級（1～19）、站位、銘文。第一輪 256 場，再取前 8＋全部等級 2048 場新種子"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
import copy
t=ARG[0];_ww=json.load(open(OUTD+('sw-fin04.json' if t=='1004' else 'sw-fin14.json'),encoding='utf8'))[0];a=[x[0] for x in _ww['team']];cards[224]['card'].update(level=70,hp=0.,attack=0.)
sd_,g_=_ww['sid'],_ww['gate'];m=mult(t,a);q=a.index(197);s2t=opencc.OpenCC('s2t').convert
def zc(st,lv,ins=None):
    j=94000000+st*1000000+lv*10000+(ins or 0)
    c=copy.copy(k(197));c.update(stars=st,level=lv,hp=0.,attack=0.)
    cost=cards[197]['cost']
    if ins is not None:
        c['inscription']=ins;cost=cost-radd(k(197)['inscription'])+radd(ins)
        if rare.get(ins,0)>=5: c['evolve']=5
    cards[j]=dict(cards[197],card=c,cost=cost);return j
put=lambda i,p=q:(a[:q]+a[q+1:])[:p]+[i]+(a[:q]+a[q+1:])[p:]
z5=zc(5,1);V=[('1★1 血咒4 現用',a),('5★1 血咒4',put(z5))]
LV=[(f'5★{l} 血咒4',put(zc(5,l))) for l in (2,3,5,8,11,15,19)]
PO_=[(f'5★1 血咒4 第{p+1}格',put(z5,p)) for p in range(8) if p!=q]
IN=[(f'5★1 {s2t(S[v])}({rare[v]}階)',put(zc(5,1,v))) for v in rare if rare[v] in(3,4,5,6) and S.get(v) and v not in conf[k(197)['id']]]
IN=[('5★1 無銘文',put(zc(5,1,0)))]+[x for x in IN if sum(cards[i]['cost'] for i in x[1])<=166]
W=V+PO_+IN;print(t,'左慈進化',k(197)['evolve'],'組數',len(W),flush=True)
if len(ARG)>1: sys.exit()
def show(W,R,pre):
    B=R[1];M=statistics.mean(B)
    for (s,_),v in sorted(zip(W,R),key=lambda z:-statistics.mean(z[1])):
        d=[x-y for x,y in zip(v,B)];print(f'{pre} {s} {statistics.mean(v)*m/100:.0f}分 對5★血咒4 {statistics.mean(d)/M*100:+.1f}% ±{1.96*statistics.stdev(d)/len(d)**.5/M*100:.1f} 中位 {statistics.median(v)*m/100:.0f}',flush=True)
R=sim(f'zc7_{t}_a',t,[x for _,x in W],256,657000000,sd_,g_)
o=sorted(range(2,len(W)),key=lambda j:-statistics.mean(R[j]))[:8]
print('第一輪前 20：',' '.join(f'{W[j][0]}{(statistics.mean(R[j])/statistics.mean(R[1])-1)*100:+.0f}%' for j in sorted(range(2,len(W)),key=lambda j:-statistics.mean(R[j]))[:20]),flush=True)
W2=V+LV+[W[j] for j in o];R2=sim(f'zc7_{t}_b',t,[x for _,x in W2],2048,658000000,sd_,g_);show(W2,R2,'複驗')
