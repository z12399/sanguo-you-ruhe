"""x7.py i 份數 場景 seed 場數 tag '前段|兵法|起始' [池過濾Pre集合]：前段後面加一張（第 7 或 8 張），全部持有卡逐張"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0,m_,t,sd,n,tag=int(ARG[0]),int(ARG[1]),ARG[2],int(ARG[3]),int(ARG[4]),ARG[5];x,s,b=ARG[6].split('|');a=T31(x);pre=lambda j:int(CB[k(j)['id']].get('Pre') or 0)
    P={}
    for i in list(cards):
        if i<400 and (isb(t,i) or pre(i)<=2) and (k(i)['level']>=40 or k(i)['stars']<=5 and (isb(t,i) or pre(i)>=2)): P.setdefault(full(i),i)
    ex={k(j)['id'] for j in a};L=[(a+[j],SIDN[s],int(b)) for f,j in sorted(P.items()) if k(j)['id'] not in ex and cost(a+[j])<=166 and ok(t,a+[j])]
    L=L[i0::m_]
    if i0==0: L.append((a,SIDN[s],int(b)))
    R=rank(f'{tag}{i0}',t,L,n,sd)
    json.dump([[full(r[1][-1]),pre(r[1][-1]),isb(t,r[1][-1]),statistics.mean(r[4]),sorted(r[4])[len(r[4])//10],sum(v<5e5 for v in r[4])/len(r[4])] for r in R],open(OUT31+f'{tag}-{t}-{i0}.json','w',encoding='utf8'),ensure_ascii=False);print(len(L))
main_()
