"""週日邪神 1101：孫尚香換成法正 5★70 之後的調整。用法 bq6.py ins|move|sid 場數"""
import sys;W,N=sys.argv[1],int(sys.argv[2]);sys.argv=['x','48']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
t='1101';b,sid,gate,l=current(t);tpl=SC[t][0];r=b[1:]
fz=cand('法正5',5,70,0)
def fzi(v):
    j=92000000+v;cards[j]=dict(cards[fz],card=dict(k(fz),inscription=v),cost=19+(radd(v) if v else 0),inscription_name='-');return j
B=r[:1]+[fz]+r[1:]
def show(tag,V,top=12):
    out=[]
    for (s,g),grp in V.items():
        SC[t]=(tpl,s,g,b);A=[a for _,a in grp];R=go(f'{tag}{s}_{g}',t,A,N,101_000_000)
        out+=[(statistics.mean(v),n) for (n,_),(_,v,_) in zip(grp,R)]
    out.sort(reverse=True);print('##',W,N,'｜'.join(f'{x/1e4:.0f} {n}' for x,n in out[:top]),flush=True)
if W=='ins':
    c=conf.get(80,set());G=[('藍瞳!',B)]
    for v in sorted(rare):
        if rare[v] in(5,6) and v not in c and k(fz)['inscription']!=v:
            a=r[:1]+[fzi(v)]+r[1:]
            if valid(a): G.append((f'{S.get(v)}({rare[v]})',a))
    print(len(G));show('i',{(sid,gate):G},16)
if W=='move':
    G=[('原順序',B)]
    for i in range(5):
        for h in range(6):
            a=B[:];x=a.pop(i);a.insert(h,x)
            if a!=B and a not in [y for _,y in G]: G.append((f'{nmi(x)} {i+1}→{h+1}',a))
    show('m',{(sid,gate):G})
if W=='sid':
    V={}
    for n,s in SIDN.items():
        if s:
            for g in (3,4): V[(s,g)]=[(f'{n}{g}',B)]
    show('s',V)
