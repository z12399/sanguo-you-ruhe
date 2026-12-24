"""徐庶銘文 × 站位，網站主推隊，第 120 關同種子。"""
import sys,json;sys.path[:0]=['tools/phone-native','src']
import smash_matchup as M
C=next(c for c in json.load(open('models/inscription-conflicts-owned-20261208.json',encoding='utf-8'))['cards'] if c['card_id']==61)
bad={x['id'] for x in C['conflicts']};X0=M.CARDS['card152']
I={'神速':2201,'還魂':2208,'重生5':2164,'假死5':2205,'豪氣':2200,'幻化!':2241,'冥陣':2203,'潛行5':2189,'推拿5':2054,'修葺5':2064,'無':0}
print('衝突',[n for n,i in I.items() if i in bad],'星',C['stars'])
I={n:i for n,i in I.items() if i not in bad}
for n,i in I.items():
    x=json.loads(json.dumps(X0));x['card']['inscription']=i;M.CARDS['X'+n]=x
r=json.load(open('evidence/smash-matchup-20261223/result.json'));W=json.load(open('evidence/smash-weak-20261224/result.json',encoding='utf-8'))['groups']
f=lambda t:['card298' if x=='card317' else x for x in t]
J=[];L=[]
for g,x in r.items():
    if g in W: t,s,w=W[g]['team'],W[g]['sid'],W[g]['gate']
    else:
        c=max(x['curves'],key=lambda c:sum(c['wins'][2:6]));t,s,w=f(c['team']),c['sid'],c['gate']
    if 'card152' not in t or g in('107','109','203','205','108'): continue
    i=t.index('card152');b=t[:i]+t[i+1:]
    for n in I:
        for d in (0,1,-1):
            p=i+d
            if 0<=p<=len(b): J.append((b[:p]+['X'+n]+b[p:],s,w,int(g),120));L.append((g,n,d))
R=M.batch(J,200,940_000_000);T={l:R[k][0]/2 for k,l in enumerate(L)}
G=list(dict.fromkeys(l[0] for l in L));print('原位',*G)
for n in I: print(n,*[T[g,n,0] for g in G],'平均',round(sum(T[g,n,0] for g in G)/len(G),1))
print('最好站位(0/後1/前1)')
for n in I:
    v=[max((T.get((g,n,d),-1),d) for d in(0,1,-1)) for g in G];print(n,*v,'平均',round(sum(a for a,_ in v)/len(G),1))
