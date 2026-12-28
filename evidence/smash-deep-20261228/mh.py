"""魔*孟獲：等級、銘文、加進哪種現有隊、不同關數。"""
from deep import *
if __name__=='__main__':
    i,s=NM['魔*孟獲'];print('魔*孟獲',i,s,cost((new(i,2201,70,s),)),flush=True);cur=json.load(open('outputs/phone-native/inv/deep800.json'));top=[(tuple(t),a,b) for t,a,b in cur]
    own=lambda n,z:find(n,z);M=lambda z=2201,lv=70:new(i,z,lv,s) if z else new(i,0,lv,s)
    A=(own('于吉','重生5'),own('沙摩柯','冥陣'),own('左慈','幻化'),own('董襲','神速'),own('鞠義','衛道'),own('甄姬','悟法'),own('徐庶','神速'),own('陳武','城主'))
    T=[('你現有核心（沒有他）',(A,8,3))]
    for p in (0,1):
        for z,n in ((2201,'神速'),(2164,'重生5'),(2203,'冥陣'),(0,'無銘文')):
            if z==0 or can(i,s,z): T.append((f'現有核心，他換沙摩柯放第{p+1}格 {n}',((M(z),A[0]) + A[2:] if p==0 else (A[0],M(z))+A[2:],8,3)))
    T.append(('同上 60級神速第2格',((A[0],M(2201,60))+A[2:],8,3)));T.append(('同上 1級神速第2格',((A[0],M(2201,1))+A[2:],8,3)))
    T+=[(f'理想隊{n+1}',t) for n,t in enumerate(top)]
    J=[];FF=(200,400,800,1500,2500)
    for _,(t,a,b) in T:
        for f in FF:
            for g in GH: J.append((t,a,b,int(g),f,45000,60))
    R=sim(J,20,1_500_000_000,200);k=len(GH)
    for x,(n,t) in enumerate(T): print(n,'統率',cost(t[0]),[round(sum(R[(x*len(FF)+y)*k:(x*len(FF)+y+1)*k])/k,1) for y in range(len(FF))],flush=True)
