from c303 import *
INS={'神速':2201,'豪氣':2200,'重生5':2164,'假死5':2205,'還魂':2208,'幻化!':2241}
def H(i,n):
    k=hyp(i,INS[n]);x=M.CARDS[k];x['cost']=int(BI[i].get('cost'))+2;x['ins_tw']=n;return k
d=lambda q:'、'.join(M.CARDS[c]['tw']+'('+M.CARDS[c]['ins_tw']+')' for c in q)
V=[]
def add(tag,q):
    if cost(q)<=166 and len(q)<=8 and len(set(map(idn,q)))==len(q): V.append((tag,q))
wo=lambda *r:[z for z in T0 if z not in r]
RR=[('card220',),('card298','card321'),('card211','card321'),('card298','card220'),('card206','card298'),('card298','card211','card321')]
for n in('神速','豪氣','重生5','假死5','還魂'):
    k=H(169,n)
    for r in RR: add('凌操',[k]+wo(*r))
    for x in('card32','card187','card152','card220'):
        for r in RR:
            b=[z for z in wo(*r) if idn(z)!=idn(x)]
            add('凌操＋神速',[k,x]+b); add('凌操＋神速',[x,k]+b)
    for x in('card32','card187','card220'): add('呂蒙拉凌操',['card101',x,k]+[z for z in wo('card298','card211','card321','card206') if idn(z)!=idn(x)])
for n in('豪氣','幻化!','還魂','重生5'):
    for r in RR:
        b=wo(*r)
        for p in(2,3): add('孫魯育',b[:p]+[H(180,n)]+b[p:])
for i,t,ns in((160,'紫虛',('神速','豪氣','幻化!')),(142,'魔孟獲',('神速','重生5'))):
    for n in ns:
        for r in RR:
            b=wo(*r)
            for p in(0,2): add(t,b[:p]+[H(i,n)]+b[p:])
print(len(V),flush=True);R=M.batch([(T0,5,5,303,150)]+[(q,5,5,303,150) for _,q in V],30,1_030_000_000);print('原',round(R[0][0]/.3));o={}
for (t,q),r in zip(V,R[1:]):o.setdefault(t,[]).append((round(r[0]/.3),q))
J=[]
for t,v in o.items():
    v.sort(key=lambda a:-a[0]);print(t,[(a,d(q)) for a,q in v[:2]],flush=True);J+=[(t,(q,s,w,303,150)) for _,q in v[:2] for s in(1,3,5,8,9,10,11) for w in(3,5)]
R=M.batch([j for _,j in J],40,1_031_000_000);b={}
for (t,j),r in zip(J,R): b.setdefault(t,[]).append((r[0],j))
fin=[('現用',(T0,5,5))]+[(t,max(v,key=lambda a:a[0])[1][:3]) for t,v in b.items()]
R=M.batch([(*j,303,f) for _,j in fin for f in(80,100,120,150)],300,1_032_000_000);res={}
for i,(t,j) in enumerate(fin):
    x=[round(r[0]/3,1) for r in R[i*4:i*4+4]];res[t]={'rates':x,'team':d(j[0]),'sid':j[1],'gate':j[2]};print(t,x,j[1:],d(j[0]),flush=True)
json.dump(res,open('outputs/phone-native/diag79/fin303.json','w',encoding='utf-8'),ensure_ascii=False)
