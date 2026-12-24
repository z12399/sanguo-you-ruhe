"""魔王複驗：第一輪最好的擺法，各銘文對照，512 場新種子。"""
import sys
_a=sys.argv[:];sys.argv=['x','8'];exec(open('bq.py',encoding='utf8').read().split("if __name__=='__main__':")[0]);t=_a[1];n=int(_a[2]);SEL=_a[3:]
NO={'幻化':2241,'悟法':2253,'無':0,'假死5':insid[norm('假死5')],'冥陣':insid[norm('冥陣')],'藍瞳':insid[norm('藍瞳')],'淨化5':insid[norm('淨化5')]}
b,sid,gate,l=current(t);SC[t]=(SC[t][0],sid,gate,b);A=[b];L=['原隊']
for x in SEL:
    c,drop,p,ins=x.split(',');s,lv=C4[c]
    r=[i for i in b if t2s(nmi(i))!=t2s(drop) and t2s(nmi(i))!=t2s(c)]
    if t2s(c) in [t2s(nmi(i)) for i in b]: r=[i for i in b if i in r or t2s(nmi(i))==t2s(drop) and drop!=c]
    for v in ins.split('/'):
        if NO[v] in conf[k([i for i in cards if i<400 and (t2s(nmi(i))==t2s(c) or (c=='沙摩柯' and k(i)['id']==170))][0])['id']]: print('不能裝',c,v);continue
        a=r[:int(p)-1]+[cand(c,s,lv,NO[v])]+r[int(p)-1:];assert valid(a);A.append(a);L.append(f'{c}{v} 換{drop}→{p}')
    if '拿掉'+drop not in L: A.append(r);L.append('拿掉'+drop)
R=go('r'+t,t,A,n,71000000+1000*int(t));B=R[0][1]
print('##',t,'原隊 %.1f ±%.1f 萬'%(statistics.mean(B)/1e4,ci(B)/1e4))
for (a,v,_),la in list(zip(R,L))[1:]:
    d=[x-y for x,y in zip(v,B)];print('   %-22s %8.1f  對原隊 %+.1f%% ±%.1f'%(la,statistics.mean(v)/1e4,100*statistics.mean(d)/statistics.mean(B),100*ci(d)/statistics.mean(B)),flush=True)
