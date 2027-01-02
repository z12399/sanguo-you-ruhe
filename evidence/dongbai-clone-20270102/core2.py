exec(open('E:/sanguo-you-ruhe/outputs/ev0102/own.py',encoding='utf8').read())
import itertools as I
N=lambda t:nz(t.split()[0]);tw=opencc.OpenCC('s2t').convert
def go(V,n,s,top,tag):
    R=[]
    for i in range(0,len(V),700): R+=run('六',V[i:i+700],n,s)
    R=sorted([x for x in R if x[2]],key=lambda x:-st.mean(x[2]));print('##',tag,len(V),n,flush=True);show(R[:6]);return [(x[0],x[1],x[0]) for x in R[:top]],R
R=sorted(sum([json.load(open(f'outputs/ev0102/core1-{k}.json',encoding='utf8')) for k in(0,1,2)],[]),key=lambda x:-x[0]);tri=[]
for m,T,_ in R:
    q=frozenset(T)
    if q not in tri: tri.append(q)
    if len(tri)==24: break
S=('援兵',5);lab=lambda T,s:' '.join(T)+' '+str(s)
V=[(lab(T,S),list(T),S) for q in tri for T in I.permutations(sorted(q)) if N(T[0])=='左慈']
_,A=go(V,8,510000000,0,'順序')
V=[(lab(x[1],(s,g)),x[1],(s,g)) for x in A[:16] for s in SID for g in(3,4,5,6)]
_,B=go(V,10,520000000,0,'兵法')
key={x[0]:x for x in V};C=[key[x[0]] for x in B[:12]]
F=[z for z in INS if IR[INS[z]] in(4,5) or z in('祝福!','幻化!','命运!','开阳!','神农!','红瞳!','青龙!','明王!')]
V=list(C)
for n_,T,s in C[:5]:
    for j,c in enumerate(T):
        if N(c) in('左慈','甄姬','王平'): continue
        for ins in F:
            x=' '.join([c.split()[0],ins]+[p for p in c.split()[1:] if p[0] in '@*'])
            if mk(x): T2=T[:j]+[x]+T[j+1:];V.append((lab(T2,s),T2,s))
_,D=go(V,8,530000000,0,'加攻卡銘文')
key.update({x[0]:x for x in V});go([key[x] for x in dict.fromkeys([x[0] for x in B[:6]]+[x[0] for x in D[:14]])],96,540000000,0,'新種子複驗')
