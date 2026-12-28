exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
t='1010';w_=json.load(open(OUTD+'ver-1010.json',encoding='utf8'))[0];a=[x[0] for x in w_['team']];s,g=w_['sid'],w_['gate']
N=lambda i:t2s(nmi(i));td,db,sx,ge,zz,hz,lk,zg=a
TD=[i for i in cards if i<400 and N(i)=='田丰'];print([full(i) for i in TD])
B=[[td,db,sx,ge,zz,hz,lk],[td,db,sx,ge,hz,zz,lk],[td,zz,hz,db,sx,ge,lk],[td,db,zz,hz,sx,ge,lk],[td,db,sx,zz,hz,ge,lk]]
L=[(a,s,g)]
for i in TD:
    for b in B:
        for q in range(8):
            x=[i if y==td else y for y in b];x.insert(q,zg)
            if ok(t,x): L.append((x,s,g))
L=uniq(L);print(len(L));p=lambda x:x.index(zg)+1
R=rank('q2a',t,L,48,420_000_000)
print('各田豐×諸葛果位置（48場，取最好的張昭／黃金粽排法，積分）')
for i in TD:
    print(full(i),[ (q,round(max([r[0] for r in R if i in r[1] and p(r[1])==q] or [0]))) for q in range(1,9)],flush=True)
# 每個位置各留前 3，再配兵法
K=[]
for q in range(1,9): K+=[r[1] for r in R if p(r[1])==q][:3]
G=uniq([(a,s,g)]+[(x,s2,g2) for x in K for s2,g2 in((2,5),(2,4),(7,4),(7,3),(11,5),(8,4),(5,4))])
R=rank('q2b',t,G,64,421_000_000)
F=[(a,s,g)]
for q in range(1,9): F+=[r[1:4] for r in R if p(r[1])==q][:1]
F+=[r[1:4] for r in R[:4]]
R=rank('q2c',t,uniq(F),1024,422_000_000);c=next(r for r in R if r[1]==a and r[2:4]==(s,g))
for r in R: print(f'{r[0]:.0f} {100*(r[0]/c[0]-1):+.1f}% 傷{statistics.mean(r[4])/1e4:.0f}萬 諸葛果第{p(r[1])}張 {INV[r[2]]}{r[3]} {" ".join(full(i) for i in r[1])}',flush=True)
json.dump([dict(score=r[0],team=[[i,full(i)] for i in r[1]],sid=r[2],gate=r[3]) for r in R],open(OUTD+'q2.json','w',encoding='utf8'),ensure_ascii=False)
