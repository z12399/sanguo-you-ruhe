from c303 import *
a,b=hyp(42,2200),hyp(42,2241);LM=['card101',a,b];XX=['card32','card152','card220','card187'];SS=['card119','card145','card191'];Y='card206'
BK=['card229','card213','card145','card220','card211','card321']
def fill(f):
    q=list(f)
    for z in BK:
        if len(q)<8 and idn(z) not in map(idn,q) and cost(q)+M.CARDS[z]['cost']<=166:q.append(z)
    return q
F=[('原隊',T0)]
for l in LM:
  for x in XX:
    for s in SS:
      for n,f in(('呂X主于',(l,x,s,Y)),('于呂X主',(Y,l,x,s)),('X呂主于',(x,l,s,Y)),('于X主呂',(Y,x,s,l))): F.append((n,fill(f)))
d=lambda q:'、'.join(M.CARDS[c]['tw']+('('+M.CARDS[c]['ins_tw']+')' if idn(c)==42 else '') for c in q)
if __name__=='__main__':
    R=M.batch([(q,5,5,303,150) for _,q in F],30,1_020_000_000);z=sorted(range(1,len(F)),key=lambda i:-R[i][0]);print('原',R[0][0]/.3)
    for i in z[:6]:print(round(R[i][0]/.3),F[i][0],d(F[i][1]))
    J=[(F[i][1],s,w,303,150) for i in z[:6] for s in M.SIDS for w in(3,5)]
    R=M.batch(J,30,1_021_000_000);y=sorted(range(len(J)),key=lambda i:-R[i][0]);print('兵法')
    for i in y[:6]:print(round(R[i][0]/.3),J[i][1:3],d(J[i][0]))
    json.dump([J[i] for i in y[:3]],open('outputs/phone-native/diag79/lm2.json','w'))
