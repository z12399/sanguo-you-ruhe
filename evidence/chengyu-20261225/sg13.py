"""a：週六早陳武複驗＋再加 5★ 程昱。b：週日邪神 5★ 程昱換魯肅後，再換一張手上的卡。"""
import sys;W=sys.argv[1];NORUN=1;sys.argv=['x']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/sg8.py',encoding='utf8').read())
S1=insid[norm('神速')]
def pr(tag,m,L,R,k=8):
    z=sorted(zip(m[1:],L[1:],R[1:]),key=lambda x:-x[0])[:k];print('##',tag,f'原隊 {m[0]/1e4:.0f}｜'+'｜'.join(f'{100*(x/m[0]-1):+.0f}±{196*statistics.stdev(r[1])/len(r[1])**.5/m[0]:.0f}% {la}' for x,la,r in z),flush=True)
if W=='a':
    t='1005';b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);q=[nmi(i) for i in b].index('吕布');r=b[:q]+b[q+1:]
    cw=pick('陈武',4,70,'神速');n=r[:2]+[cw]+r[2:];print([nmi(i) for i in n],'統率',sum(cards[i]['cost'] for i in n),'原',sum(cards[i]['cost'] for i in b),flush=True)
    R=go('h13v',t,[b,n],1200,160_000_000);pr('陳武複驗',[statistics.mean(v) for _,v,_ in R],['原隊','陳武換呂布→3'],R)
    A=[b,n];L=['原隊','只換陳武']
    for lv,v in ((30,0),(60,S1)):
        j=cyl(v,5,lv)
        for x in range(1,8):
            y=n[:x]+n[x+1:]
            for p in range(1,8):
                a=y[:p]+[j]+y[p:]
                if valid(a): A.append(a);L.append(f'陳武＋程昱Lv{lv} 換{nmi(n[x])}→{p+1}')
    R=go('h13a',t,A,60,161_000_000);pr('週六早 陳武＋程昱',[statistics.mean(v) for _,v,_ in R],L,R)
else:
    t='1101';b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);n=[nmi(i) for i in b];q=n.index('鲁肃');r=b[:q]+b[q+1:];j=cyl(S1,5,70);c=r[:4]+[j]+r[4:]
    A=[b,c];L=['原隊','只換程昱'];seen=set()
    for i in sorted(cards):
        if i>=400 or k(i)['level']<60 or nmi(i) in [nmi(z) for z in c] : continue
        s=(k(i)['id'],k(i)['stars'],k(i)['inscription'])
        if s in seen: continue
        seen.add(s)
        for x in (2,3):
            a=c[:x]+[i]+c[x+1:]
            if valid(a): A.append(a);L.append(f"程昱＋{nmi(i)}{S.get(k(i)['inscription'],'無')} 換{nmi(c[x])}")
    print(len(A),[nmi(i) for i in c],flush=True);R=go('h13b',t,A,24,162_000_000);pr('週日 程昱＋一張',[statistics.mean(v) for _,v,_ in R],L,R)
