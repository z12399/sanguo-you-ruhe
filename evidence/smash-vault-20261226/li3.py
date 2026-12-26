"""複驗：把初篩（li1、li2A、li2B）領先的組合用新種子 300 場重測，附同卡同位原銘文與背包備用六階。"""
from li1 import *
a=json.load(open('outputs/phone-native/diag79/li2A.json'));b=json.load(open('outputs/phone-native/diag79/li2B.json'))
C=[];BK=[]
bad=json.load(open('outputs/phone-native/diag79/r25b.json'))
def put2(k,i): return k if not i else put(k,i)
def team(g,kind,k,pos,i):
    t=TT[g][0]
    if kind=='移位': r=[z for z in t if z!=k];return r[:pos-1]+[put2(k,i)]+r[pos-1:]
    if kind=='替補': n,x=k.split('>');return [put2(n,i) if z==x else z for z in t]
    return [put2(k,i) if z==k else z for z in t]
for l,v in json.load(open('outputs/phone-native/diag79/li1.json')):
    g,k,i=l
    if k: C.append((v-dict((x[0][0],x[1]) for x in json.load(open('outputs/phone-native/diag79/li1.json')) if not x[0][1])[g],g,'原位',k,0,i))
for d in(a,b):
    base={l[0]:v for l,v,_ in d if l[1]=='現用'}
    C+=[(v-base[l[0]],*l) for l,v,_ in d if l[4]]
pick=[]
for i in(2245,2256,2252):
    seen={}
    for c in sorted([c for c in C if c[5]==i],key=lambda c:-c[0]):
        if seen.get(c[1],0)<1 and c[0]>=3: seen[c[1]]=seen.get(c[1],0)+1;pick.append(c)
        if sum(seen.values())>=6: break
J=[];L=[];S=set()
for c in pick:
    d,g,kind,k,pos,i=c;print('入選',round(d,1),g,kind,I[i],pos,k)
    for ii in[0,2245,2256,2252]+BK:
        kk=k.split('>')[0]
        if ii and kk in OK and ii not in OK[kk]: continue
        if ii and kk in bad and ii in(2245,2256,2252) and ii not in bad[kk]: continue
        if ii and kk not in OK and ii in BK: continue
        if ii and M.CARDS[kk]['card']['inscription']==ii: continue
        if (g,kind,k,pos,ii) in S: continue
        z=team(g,kind,k,pos,ii)
        if cost(z)<=166:
            S.add((g,kind,k,pos,ii))
            for f in(120,150): J.append((z,*TT[g][1:3],int(g),f));L.append((g,kind,k,pos,ii,f))
for g in{c[1] for c in pick}:
    for f in(120,150): J.append((*TT[g][:3],int(g),f));L.append((g,'現用','',0,0,f))
bat();print(len(J),flush=True);A=[]
for u in range(0,len(J),40): A+=M.batch(J[u:u+40],300,1_130_000_000);print('.',end='',flush=True)
o={l:r[0]/3 for l,r in zip(L,A)};print()
for g,kind,k,pos in dict.fromkeys(l[:4] for l in L if l[1]!='現用'):
    kk=k.split('>');print(g,'現用',[round(o[g,'現用','',0,0,f]) for f in(120,150)],kind,lab(kk[0]),('換 '+lab(kk[1])) if len(kk)>1 else '','第',pos,'格' if pos else '')
    print('    ',{I.get(l[4],'原銘文'):(round(o[l]),round(o[l[:5]+(150,)])) for l in L if l[:4]==(g,kind,k,pos) and l[5]==120})
json.dump([(l,v,j[:3]) for (l,v),j in zip(o.items(),J)],open('outputs/phone-native/diag79/li3.json','w'));bat()
