"""甄姬 314 的牆：第1格需要一張能打亂開場的卡。角色已定，才掃現有卡放第1格（後接魔*孟獲隊）。"""
from legal import *
if __name__=='__main__':
    i,s=NM['魔*孟獲'];o=find;M=new(i,0,70,s);R0=[o('于吉','重生5'),o('左慈','幻化'),o('董襲','神速'),o('甄姬','悟法'),o('徐庶','神速')]
    T=[];seen=set()
    for k,x in CARDS.items():
        c=x['card'];z=(c['id'],c['inscription'])
        if int(c['level'])<50 or z in seen or x['tw']=='馬騰': continue
        q=(k,M,*[r for r in R0 if cid(r)!=c['id']])
        if ok(q): seen.add(z);T.append((q,8,3))
    print(len(T),'張',flush=True);r=sim([(*t,314,1499,45000,60) for t in T],8,1_860_000_000,166)
    b=sorted(zip(r,T),key=lambda x:-x[0])[:12];r=sim([(*t,314,f,45000,60) for _,t in b for f in (1000,1499,2199)],40,1_861_000_000,166)
    for a,(z,t) in enumerate(b): print(lab(t[0][0]),'初篩',z,'新種子 1000/1499/2199:',r[a*3:a*3+3],flush=True)
