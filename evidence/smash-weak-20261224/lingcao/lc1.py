from c303 import *
J=[];L=[]
for lv in(1,40,60,70):
    k=hyp(169,2201,lv);x=json.loads(json.dumps(M.CARDS[k]));x['card']['stars']=1;M.CARDS[f'Q{lv}']=x
    t2,s2,w2,_=teams()['302']
    for g,q,s,w in((303,[f'Q{lv}']+[z for z in T0 if z!='card220'],5,5),(302,[f'Q{lv}']+[z for z in t2 if z!='card226'],s2,w2)):
        for f in(80,100,120,150):J.append((q,s,w,g,f));L.append((g,lv))
R=M.batch(J,200,1_050_000_000)
for i in range(0,len(J),4):print(L[i],[r[0]/2 for r in R[i:i+4]])
