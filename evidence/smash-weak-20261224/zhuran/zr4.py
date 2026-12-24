"""朱然（幻化!）隊：補空位→選兵法與回合→新種子對現用隊。"""
from zr1 import *
M.CARDS['ZR']=zr(2241)
a=json.load(open('outputs/phone-native/diag79/zr1.json'));b=json.load(open('outputs/phone-native/diag79/zr2.json'));T=teams()
FL={'301':120,'303':120,'302':120,'111':130}
FILL=['card39','card321','card159','card206','card298','card211','card82','card94','card150','card220','card111','card175']
idn=lambda q:[M.CARDS[z]['card']['id'] for z in q];C={}
for g in T:
    if g in b or g in a: C[g]=(b.get(g,[])[:2]+a.get(g,[])[:2])[:3]
def run(name,J,n,s):
    R=M.batch(J,n,s);print(name,len(J),flush=True);o={}
    for j,(w,_) in zip(J,R): o.setdefault(str(j[3]),[]).append((w/n,j))
    return {g:sorted(v,key=lambda x:-x[0]) for g,v in o.items()}
J=[]
for g,v in C.items():
    fl=FL.get(g,150)
    for q,s,w,_,_ in v:
        J.append((q,s,w,int(g),fl))
        if len(q)<8:
            for c in FILL:
                for k in dict.fromkeys((0,3,len(q))):
                    y=q[:k]+[c]+q[k:]
                    if cost(y)<=166 and len(set(idn(y)))==len(y): J.append((y,s,w,int(g),fl))
r=run('補位',J,40,990_000_000)
J=[]
for g,v in r.items():
    for _,j in v[:2]: J+=[(j[0],s,w,j[3],j[4]) for s in M.SIDS for w in((3,5) if j[2]!=4 else(4,5))]
r2=run('兵法',J,40,991_000_000)
J=[x[1] for g in r for x in r[g][:2]+r2[g][:4]];u=[]
for j in J:
    if j not in u:u.append(j)
r3=run('複選',u,150,992_000_000)
J=[];F=(80,100,120,150,200)
for g,v in r3.items():
    t,s,w,_=T[g];j=v[0][1]
    J+=[(t,s,w,int(g),f) for f in F]+[(j[0],j[1],j[2],int(g),f) for f in F]
R=M.batch(J,300,993_000_000);out={}
for i in range(0,len(J),10):
    g=str(J[i][3]);x=[round(R[i+k][0]/3,1) for k in range(10)];j=J[i+5]
    print(g,'現用',x[:5],'朱然',x[5:],j[1:3],nm(j[0]),flush=True);out[g]={'old':x[:5],'new':x[5:],'team':[z for z in j[0]],'sid':j[1],'gate':j[2]}
json.dump(out,open('outputs/phone-native/diag79/zr4.json','w'))
