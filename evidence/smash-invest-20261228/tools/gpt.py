"""GPT 提案（全用現有卡）對照現用隊：301 廖化第六格、301 諸葛果第二格、303 關索首位。"""
from up import *
A=lambda *z:tuple(find(*x) for x in z)
T=('童淵','貪狼');L=('呂布','幻化');P=('龐德','幻化');D=('董襲','神速');Z=('左慈','幻化');C=('陳武','城主');Y=('甄姬','悟法');S=('沙摩柯','冥陣');Y3=('于吉','重生5');GZ=('諸葛果','推拿5')
if __name__=='__main__':
    K=[]
    for n,g,t,s in [('301廖化',301,A(T,L,P,D,Z,('廖化','冥陣'),C,Y),(8,5)),('301諸葛果',301,A(T,GZ,P,D,Z,('曹仁','冥陣'),C,Y),(8,5)),('303關索',303,A(('關索','假死3'),Y3,T,Z,D,Y,S,C),(5,5))]:
        print(n,ok(t),[lab(c) for c in t]);K.append((n,g,(t,*s)))
    J=[];N_=[]
    for g in (301,303):
        for c in tops(str(g),2): J.append((*c,g,150));N_.append(f'{g}現用')
    for n,g,c in K:
        for s,w in {(c[1],c[2]),(8,5),(8,3),(5,5),(5,3)}: J.append((c[0],s,w,g,150));N_.append(n)
    for n,j,r in zip(N_,J,sim(J,300,990_000_000)): print(n,j[1:3],round(r,1))
