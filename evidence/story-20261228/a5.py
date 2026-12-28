"""核心：于吉→沙摩柯→陳武→賈詡→鞠義→甄姬→X→左慈（復生）。敗局 96% 是破牆：放護牆卡。"""
from nh import *
core=[YJ,MO,CW,103,JY,ZJ,ZC]
V=[];S=set()
def add(a,s=8,g=3):
    k=(tuple(a),s,g)
    if k not in S and valid(K,a): S.add(k); V.append((list(a),s,g))
for a in ([YJ,MO,CW,103,JY,ZJ,94,ZC],[YJ,MO,CW,103,JY,ZJ,ZC,XS],core): add(a)
for w in (111,220,61,175,100,109,18,CW2):          # 李儒、董襲神速、董襲淨化、司馬徽、袁術、曹仁、皇甫嵩、陳武神速
    for p in (0,1,2,3,4,6,7): add(core[:p]+[w]+core[p:])
    for d in (CW,103,ZJ,JY):                        # 換掉一張核心，護牆卡放那格＋補徐庶
        b=[w if x==d else x for x in core]; add(b); add(b+[XS]); add(b+[94])
print(len(V)); run('a5',K,V,310000000,256); rep('a5',22)
