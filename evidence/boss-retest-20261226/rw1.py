"""12/26 重測：升星後的現用隊。用法 rw1.py base|sid|move 場景 場數"""
import pathlib
_rt=pathlib.Path.read_text
def _r(self,*a,**k):
    if self.name=="smash-prep.json": self=pathlib.Path("E:/sanguo-you-ruhe/outputs/claude-hh1224/site/data/smash-prep.json")
    return _rt(self,*a,**k)
pathlib.Path.read_text=_r
import sys;W,t,N=sys.argv[1],sys.argv[2],int(sys.argv[3]);sys.argv=['x','48']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
b,sid,gate,l=current(t);tpl=SC[t][0];who={'1101':'王平','1003':'左慈','1013':'左慈'}[t]
q=next(i for i,x in enumerate(b) if t2s(nmi(x))==t2s(who));o=b[q]
assert k(o)['stars']==4,k(o)
up=93000000+int(t);cards[up]=dict(cards[o],card=dict(k(o),stars=5));B=b[:q]+[up]+b[q+1:]
assert valid(b) and valid(B)
def line(n,v):
    s=sorted(v);return f'{n}  平均 {statistics.mean(v)/1e4:.1f} 萬 ±{1.96*statistics.stdev(v)/len(v)**.5/1e4:.1f}｜P10 {s[len(s)//10]/1e4:.0f}｜中位 {statistics.median(v)/1e4:.0f}｜P90 {s[len(s)*9//10]/1e4:.0f}｜低於50萬 {sum(x<5e5 for x in v)/len(v):.1%}'
def show(tag,V,start,top=14):
    out=[]
    for (s,g),grp in V.items():
        SC[t]=(tpl,s,g,b);R=go(f'rw{tag}{t}_{s}_{g}',t,[a for _,a in grp],N,start);out+=[(statistics.mean(v),n) for (n,_),(_,v,_) in zip(grp,R)]
    out.sort(reverse=True);print('##',t,W,N,len(out),'｜'.join(f'{x/1e4:.0f} {n}' for x,n in out[:top]),flush=True)
if W=='base':
    G=[(who+' 4★',b),(who+' 5★',B)]
    if t=='1101':
        fz=cand('法正5',5,70,0);G+=[('王平 5★＋法正 5★ 換孫尚香第 2 位',B[1:2]+[fz]+B[2:])]
        assert valid(G[-1][1])
    SC[t]=(tpl,sid,gate,b);R=go('rwb'+t,t,[a for _,a in G],N,110_000_000)
    print('##',t,l['strategy']['name'],gate)
    for (n,_),(_,v,_) in zip(G,R): print(line(n,v),flush=True)
    x,y=R[0][1],R[1][1]
    if len(x)==len(y): d=[j-i for i,j in zip(x,y)];print(f'成對差 {statistics.mean(d)/1e4:+.1f} 萬 ±{1.96*statistics.stdev(d)/len(d)**.5/1e4:.1f}（{100*statistics.mean(d)/statistics.mean(x):+.1f}%）')
if W=='sid':
    show('s',{(s,g):[(f'{n}第{g}',B)] for n,s in SIDN.items() if s and n not in('封印','禁言','繳械','修葺','暈眩') for g in (3,4,5)},112_000_000)
if W=='move':
    G=[('原順序',B)]
    for i in range(len(B)):
        for h in range(len(B)):
            a=B[:];x=a.pop(i);a.insert(h,x)
            if a not in [y for _,y in G]: G.append((f'{nmi(x)} {i+1}→{h+1}',a))
    show('m',{(sid,gate):G},113_000_000)
