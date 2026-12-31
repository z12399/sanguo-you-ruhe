"""f1.py i n 場景 場數 seed0 tag 兵法清單 '隊' …：決選（同種子成對）"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0,n0,t,n,sd,tag=int(ARG[0]),int(ARG[1]),ARG[2],int(ARG[3]),int(ARG[4]),ARG[5];S_=[(SIDN[x[:-1]],int(x[-1])) for x in ARG[6].split(',')];t0=time.time();L=[]
    for x in ARG[7:]:
        only=None
        if '|' in x: x,q=x.split('|');only=[(SIDN[q[:-1]],int(q[-1]))]
        a=T31(x)
        while cost(a)>166: a=a[:-1]
        if not ok(t,a): print('不合法',x);continue
        for s,g in only or S_: L.append((a,s,g))
    N=len(L);L=L[i0::n0];R=rank2(f'{tag}{i0}',t,L,n,sd,6);dump(f'{tag}-{i0}.json',R);print('隊',N,f'{time.time()-t0:.0f}秒')
main_()
