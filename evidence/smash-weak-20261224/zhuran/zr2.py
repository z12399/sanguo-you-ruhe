"""統率滿的隊：拿掉兩張、放入朱然（第 1、2、中、末位）。"""
from zr1 import *
import itertools
J=[];L=[];T=teams();best={}
for g in ('301','303','202','304','302'):
    t,s,w,p=T[g];print(g,'統率',cost(t),nm(t),flush=True);J.append((t,s,w,int(g),120));L.append((g,'原隊'))
    for i,j in itertools.combinations(range(len(t)),2):
        b=[z for k,z in enumerate(t) if k not in(i,j)]
        for k in (0,1,4,len(b)):
            q=b[:k]+['ZR']+b[k:]
            if cost(q)<=166: J.append((q,s,w,int(g),120));L.append((g,'拿掉'+M.CARDS[t[i]]['tw']+M.CARDS[t[j]]['tw']+f'→第{k+1}'))
print(len(J),flush=True);R=M.batch(J,40,980_000_000);o={}
for i,(g,n) in enumerate(L): o.setdefault(g,[]).append((R[i][0]*2.5,n,J[i]))
for g,v in o.items():
    z=sorted(v[1:],key=lambda x:-x[0]);print(g,'原',v[0][0],[(a,n) for a,n,_ in z[:7]]);best[g]=[x[2] for x in z[:4]]
json.dump(best,open('outputs/phone-native/diag79/zr2.json','w'))
