import rogsim as R
print([(a,b,len(v),[i for i in v if i not in R.ROG]) for a,b,v in R.SECTIONS])
A=R.deck([('曹洪','假死4'),('荀彧','反噬5'),('文鸳','反击5'),('曹操','毒咒4'),('徐晃','净化4'),('司马徽','假死5'),('张郃','重伤4'),('刘晔','假死4')])
B=R.deck([('兀突骨',''),('司马徽',''),('孟获',''),('鞠义',''),('祝融',''),('马腾',''),('黄忠','')])
print(R.cost(A),R.cost(B),R.cap(50),R.cap(60))
for st in (50,60,80):
    ids=R.level_ids(st)
    J=[(d,sid,0,st,l) for d in (A,B) for sid in (1,8,16) for l in ids]
    res=R.run(J,48,quiet=False)
    k=0
    for nm in 'AB':
        for sid in (1,8,16):
            x=res[k:k+len(ids)]; k+=len(ids)
            print(st,nm,sid,'平均%.1f'%(100*sum(o['win'] for o in x)/sum(o['n'] for o in x)),' '.join('%d:%d'%(l,100*o['win']/o['n']) for l,o in zip(ids,x)))
