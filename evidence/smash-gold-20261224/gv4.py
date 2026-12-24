"""龐德 1～5★ 對現用隊；呂布 1～5★（301、111、304）。第120關同種子。"""
from c303 import *
J=[];L=[]
for n,gs in(('龐德',('200','301','304','306','307')),('呂布',('111','301','304'))):
    for g in gs:
        t,s,w,_=teams()[g];k=next(z for z in t if M.CARDS[z]['tw']==n)
        for st in range(1,6):
            x=json.loads(json.dumps(M.CARDS[k]));x['card']['stars']=st;M.CARDS[f'W{n}{st}']=x
            J.append(([f'W{n}{st}' if z==k else z for z in t],s,w,int(g),120));L.append((n,g,st))
R=M.batch(J,200,1_090_000_000)
for i in range(0,len(J),5): print(L[i][:2],[r[0]/2 for r in R[i:i+5]])
