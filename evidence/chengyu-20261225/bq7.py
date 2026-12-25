"""週六早 1005：程昱換呂布第 3 位複驗＋手上所有卡放同一格。用法 bq7.py ver|pool 場數"""
import sys;W,N=sys.argv[1],int(sys.argv[2]);sys.argv=['x','48']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
t='1005';b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b)
q=[t2s(nmi(i)) for i in b].index('吕布');r=b[:q]+b[q+1:]
I=lambda n:insid[norm(n)]
if W=='ver':
    print([(nmi(i),k(i)['stars'],k(i)['level'],S.get(k(i)['inscription'])) for i in b],sid,gate,'統率',sum(cards[i]['cost'] for i in b))
    A=[b,r];L=['原隊','拿掉呂布']
    for n in ('神速','無','冥陣','假死5','淨化5'):
        j=cand('程昱',1,70,0 if n=='無' else I(n));a=r[:2]+[j]+r[2:]
        if valid(a): A.append(a);L.append(f'程昱{n} 換呂布→3')
    x=[t2s(nmi(i)) for i in b].index('小乔');z=b[:x]+b[x+1:]
    A.append(z);L.append('拿掉小喬')
    for n in ('法正4','法正5'):
        a=z[:2]+[cand(n,*C4[n],0)]+z[2:];A.append(a);L.append(n+' 換小喬→3')
    seed=103_000_000
else:
    nn={nmi(i) for i in r};A=[b,r[:2]+[cand('程昱',1,70,I('神速'))]+r[2:]];L=['原隊','*程昱 1★70 神速']
    for i in sorted(cards):
        if i>=400 or nmi(i) in nn: continue
        a=r[:2]+[i]+r[2:];d=f"{nmi(i)} {k(i)['stars']}★{k(i)['level']} {S.get(k(i)['inscription'],'無')}"
        if d in L or not valid(a) or k(i)['level']<50: continue
        A.append(a);L.append(d)
    seed=104_000_000
R=go('f'+W+t,t,A,N,seed);o=sorted([(statistics.mean(v),n,1.96*statistics.stdev(v)/len(v)**.5) for (_,v,_),n in zip(R,L)],reverse=True)
m=next(x for x,n,_ in o if n=='原隊');print(len(o),'組')
for x,n,e in o[:(20 if W=='pool' else 99)]+([y for y in o[20:] if y[1] in('原隊','*程昱 1★70 神速')] if W=='pool' else []): print(f'{n}  {x/1e4:.1f} 萬 ±{e/1e4:.1f}（{100*(x/m-1):+.1f}%）')
