from r26 import *
import time
S=json.load(open('site/data/smash-matchup.json',encoding='utf-8'))
FL=[80,90,100,110,120,150];N=300
r=json.load(open('evidence/smash-matchup-20261223/result.json'));T=teams25();J=[];L=[]
for g in S['groups']:
    if g['to']<149: continue
    i=g['id'];t,s,w,_=T[i]
    J+=[(t,s,w,int(i),f) for f in FL];L.append((i,'main',t,s,w,g['main']['rates']))
print(len(J)*N,bat(),flush=True);t0=time.time();R=[]
for a in range(0,len(J),30): R+=M.batch(J[a:a+30],N,1_300_000_000);print(a,round(time.time()-t0),flush=True)
o={}
for k,(i,_,t,s,w,old) in enumerate(L):
    n=[round(x[0]/N*100,1) for x in R[k*6:k*6+6]];p=[old[S['floors'].index(f)] for f in FL]
    o[i]={'team':t,'sid':s,'gate':w,'new':n,'old':p};print(i,'新',n,'舊',p,flush=True)
json.dump(o,open('outputs/phone-native/diag79/s1.json','w'))
