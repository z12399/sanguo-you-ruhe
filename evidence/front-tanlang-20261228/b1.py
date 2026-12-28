import sys;MODE=sys.argv[1:]
exec(open('E:/sanguo-you-ruhe/outputs/ev29/core.py',encoding='utf8').read())
t=MODE[0];n=int(MODE[1]);b,sid,gate,l=current(t);W=insid[norm('貪狼!')]
idx=lambda q_:next(i for i,c in enumerate(b) if t2s(nmi(c))==t2s(q_))
print(t,[full(i) for i in b],'兵法',sid,'第',gate,'統',sum(cards[i]['cost'] for i in b),flush=True)
LV={'沙摩柯':80,'諸葛果':80,'呂布':70}
def X(q_):
    z=[i for i in POOL if t2s(nmi(i))==t2s(q_) and i<400];i=max(z,key=lambda i:(k(i)['stars'],k(i)['level']));return hyp(i,W,LV.get(q_,70))
q=idx('童淵');A=[b];N=['現用 童淵']
C=['沙摩柯','呂布','諸葛果','董白','趙雲','關羽','曹操','王平','張郃','關索','陳到','張飛','馬超','許褚','王越','孫策','太史慈']
have={t2s(nmi(i)) for i in b}
for nn in C:
    if t2s(nn) in have: print('已在隊',nn);continue
    A.append(b[:q]+[X(nn)]+b[q+1:]);N.append('單吞 '+nn)
p=idx('龐德')
for fd in ('呂布','沙摩柯'):
    for nn in ['童淵','沙摩柯','呂布','諸葛果','董白','趙雲','關羽','曹操']:
        if nn==fd or t2s(nn) in have and nn!='童淵': continue
        x=b[q] if nn=='童淵' else X(nn)
        r=[c for c in b if c not in (b[q],b[p])]
        a=[X(fd),b[p],x]+r[:5]
        while sum(cards[i]['cost'] for i in a)>166: a.pop()
        A.append(a);N.append(f'鏈吞 {fd}→{nn}（{len(a)}張）')
R=sim(f'fr{t}',t,A,n,4_400_000,sid,gate);B=statistics.mean(R[0])
for m,a,v in sorted(zip(N,A,R),key=lambda z:-statistics.mean(z[2])): print(f'{statistics.mean(v)/1e4:7.1f}萬 {statistics.mean(v)/B-1:+.0%} P10 {sorted(v)[len(v)//10]/1e4:.0f} {m} 統{sum(cards[i]["cost"] for i in a)}',flush=True)
