"""x9.py i 份數 場景 seed 場數 tag '隊|兵法|起始' …：每隊前五格與隊尾逐格換持有卡（條件：收掉陸抗或複製錯時撐得住），看崩盤率"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0,m_,t,sd,n,tag=int(ARG[0]),int(ARG[1]),ARG[2],int(ARG[3]),int(ARG[4]),ARG[5];P={}
    for i in list(cards):
        if i<400 and k(i)['level']>=40: P.setdefault(full(i),i)
    L=[]
    for q in ARG[6:]:
        x,s,b=q.split('|');a=T31(x);z=next(j for j,c in enumerate(a) if full(c).startswith('左慈'));L.append((a,SIDN[s],int(b)))
        for p in list(range(z))+[len(a)]:
            for f,j in sorted(P.items()):
                y=a[:p]+[j]+a[p+1:]
                if k(j)['id'] in {k(c)['id'] for e,c in enumerate(a) if e!=p} or cost(y)>166 or not ok(t,y): continue
                L.append((y,SIDN[s],int(b)))
    L=L[i0::m_];O=[]
    for c in range(0,len(L),60):
        for r in rank(f'{tag}{i0}_{c}',t,L[c:c+60],n,sd): O.append([[full(j) for j in r[1]],r[2],r[3],mult(t,r[1]),list(r[4])])
        json.dump(O,open(OUT31+f'{tag}-{t}-{i0}.json','w',encoding='utf8'),ensure_ascii=False)
    print(len(L))
main_()
