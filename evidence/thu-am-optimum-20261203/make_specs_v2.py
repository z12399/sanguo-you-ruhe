import json,itertools
def spec(name,variants,seeds,control):
    json.dump({"out":"unused","seeds":list(seeds),"control":control,
      "scenario":"models/boss-rotation-special1003-scenario-20261102-v2.json","variants":variants},
      open(f'outputs/thu-opt2/{name}-spec.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
def V(lineup,sid=5,gate=4,lvl=60):return {"lineup":lineup,"sid":sid,"lvl":lvl,"gate":gate}
# 銘文
HQ,WF,DD,XY,JL,TL,HH='+2200','+2253','+2292','+2290','+2294','+2246','+2241'
# 符文
JS,HQr,HN,JG,XB,SG='#6758','#6756','#6801','#6806','#6808','#6803'
LR,ZX='card112','card67'
# 上一版最優解 W1（Lv70、龐德 1★80）
W1=V(['card146#6758','card214','new178~70+2253#6756','new167~70+2200#6801','new174~70+2200#6758','card212+2253#6758',LR,ZX])
def L9(ty=TL+JS,pd='card214@5~90'+HH,zn=WF+HQr,xz=HQ+HN,fu=HQ+JS,zj=WF+JS,order='寧戲伏甄',sub=None,b7=LR,b8=ZX,**kw):
    c={'寧':'new178~90'+zn,'戲':'new167~90'+xz,'伏':'new174~90'+fu,'甄':'card212~90'+zj}
    if sub:c.update(sub)
    return V(['card146~90'+ty,pd]+[c[k] for k in order]+[b7,b8],**kw)
N={
 'N0 上版最優 W1':W1,
 'N1 全員 Lv90 龐德1★':L9(pd='card214~90'+HH),
 'N2 全員 Lv90 龐德5★':L9(),
 'N3 N2+甄姬得道':L9(zj=DD+JS),
 'N4 N3+張寧得道':L9(zj=DD+JS,zn=DD+HQr),
 'N5 N4+戲伏信仰':L9(zj=DD+JS,zn=DD+HQr,xz=XY+HN,fu=XY+JS),
 'N6 N3+張寧激勵':L9(zj=DD+JS,zn=JL+HQr),
 'N7 N4+伏激勵假死':L9(zj=DD+JS,zn=DD+HQr,fu=JL+JS),
 'N8 N4+伏激勵豪氣符':L9(zj=DD+JS,zn=DD+HQr,fu=JL+HQr),
 'N9 N4+戲激勵化娘':L9(zj=DD+JS,zn=DD+HQr,xz=JL+HN),
 'N10 N4+戲激勵豪氣符':L9(zj=DD+JS,zn=DD+HQr,xz=JL+HQr),
 'N11 N4 甄姬激勵':L9(zj=JL+JS,zn=DD+HQr),
 'N12 N4+童淵金戈':L9(zj=DD+JS,zn=DD+HQr,ty=TL+JG),
 'N13 N4+龐德雄兵':L9(zj=DD+JS,zn=DD+HQr,pd='card214@5~90'+HH+XB),
 'N14 N4 張仲景化娘換戲':L9(zj=DD+JS,zn=DD+HQr,sub={'戲':'new158~90'+HQ+HN}),
 'N15 N14+甄姬得道豪氣符':L9(zj=DD+HQr,zn=DD+HQr,sub={'戲':'new158~90'+HQ+HN}),
 'N16 N4 張仲景換伏':L9(zj=DD+JS,zn=DD+HQr,sub={'伏':'new158~90'+DD+HQr}),
 'N17 N4 鼓舞Lv100':L9(zj=DD+JS,zn=DD+HQr,lvl=100),
}
spec('N',N,range(40000,40300),'N0 上版最優 W1')
# 龐德 5★ 有天罡（抵抗吞噬），貪狼吞不到 → 龐德一律 1★
P1='card214~90'+HH
def M9(**kw):return L9(pd=kw.pop('pd',P1),**kw)
O={
 'N0 上版最優 W1':W1,
 'O1 全員Lv90 龐德1★':M9(),
 'O3 O1+甄姬得道':M9(zj=DD+JS),
 'O4 O3+張寧得道':M9(zj=DD+JS,zn=DD+HQr),
 'O4b O1+張寧得道':M9(zn=DD+HQr),
 'O5 O4+戲伏信仰':M9(zj=DD+JS,zn=DD+HQr,xz=XY+HN,fu=XY+JS),
 'O6 O3+張寧激勵':M9(zj=DD+JS,zn=JL+HQr),
 'O7 O4+伏激勵假死':M9(zj=DD+JS,zn=DD+HQr,fu=JL+JS),
 'O8 O4+伏激勵豪氣符':M9(zj=DD+JS,zn=DD+HQr,fu=JL+HQr),
 'O9 O4+戲激勵化娘':M9(zj=DD+JS,zn=DD+HQr,xz=JL+HN),
 'O10 O4+戲激勵豪氣符':M9(zj=DD+JS,zn=DD+HQr,xz=JL+HQr),
 'O11 O4 甄姬激勵':M9(zj=JL+JS,zn=DD+HQr),
 'O12 O4+童淵金戈':M9(zj=DD+JS,zn=DD+HQr,ty=TL+JG),
 'O14 O4 張仲景化娘換戲':M9(zj=DD+JS,zn=DD+HQr,sub={'戲':'new158~90'+HQ+HN}),
 'O15 O14+甄姬得道豪氣符':M9(zj=DD+HQr,zn=DD+HQr,sub={'戲':'new158~90'+HQ+HN}),
 'O16 O4 張仲景換伏':M9(zj=DD+JS,zn=DD+HQr,sub={'伏':'new158~90'+DD+HQr}),
 'O17 O4 鼓舞Lv100':M9(zj=DD+JS,zn=DD+HQr,lvl=100),
 'O18 O4 後備蜀國符':M9(zj=DD+JS,zn=DD+HQr,b7='card112~90'+SG,b8='card67~60'),
}
spec('O',O,range(40000,40300),'N0 上版最優 W1')
ZZJb='new158~90'+HQ  # 張仲景當後備：特殊卡，不上場
def P9(**kw):
    base=dict(zj=DD+JS,zn=DD+HQr,fu=JL+JS);base.update(kw);return M9(**base)
P={
 'O7 伏激勵假死':P9(),
 'P1 O7+戲激勵化娘':P9(xz=JL+HN),
 'P2 O7+戲激勵豪氣符':P9(xz=JL+HQr),
 'P3 O7+寧激勵':P9(zn=JL+HQr),
 'P4 O7+寧戲激勵(化娘)':P9(zn=JL+HQr,xz=JL+HN),
 'P5 O7+寧戲激勵(豪氣符)':P9(zn=JL+HQr,xz=JL+HQr),
 'P6 P4+甄激勵':P9(zn=JL+HQr,xz=JL+HN,zj=JL+JS),
 'P7 O7 後備張仲景':P9(b7=ZZJb),
 'P8 O7 寧伏戲甄':P9(order='寧伏戲甄'),
 'P9 O7 伏寧戲甄':P9(order='伏寧戲甄'),
 'P10 O7 寧戲甄伏':P9(order='寧戲甄伏'),
}
spec('P',P,range(40000,40300),'O7 伏激勵假死')
YQ='+2296'  # 月祈*
def Q9(**kw):
    base=dict(zj=DD+JS,zn=DD+HQr,fu=JL+JS,xz=JL+HN);base.update(kw);return M9(**base)
Q={'P1 寧戲伏甄':Q9()}
for p in itertools.permutations('寧戲伏甄'):
    s=''.join(p)
    if s!='寧戲伏甄':Q['P1 序'+s]=Q9(order=s)
Q.update({
 'Q1 P1 後備張仲景':Q9(b7=ZZJb),
 'Q2 P1 張寧月祈':Q9(zn=YQ+HQr),
 'Q3 P1 甄姬月祈':Q9(zj=YQ+JS),
 'Q4 P1 甄姬得道豪氣符 後備張仲景':Q9(zj=DD+HQr,b7=ZZJb),
 'Q5 P1 鼓舞第3回合':Q9(gate=3),
 'Q6 P1 援兵':Q9(sid=2,gate=5),
 'Q7 P1 石膚':Q9(sid=3),
})
spec('Q',Q,range(40000,40300),'P1 寧戲伏甄')
VX={
 'X1 激勵版 後備張仲景 鼓舞':Q9(b7=ZZJb),
 'X2 激勵版 後備張仲景 石膚':Q9(b7=ZZJb,sid=3),
 'X3 激勵版 張寧月祈 後備張仲景':Q9(zn=YQ+HQr,b7=ZZJb),
 'X4 得道版(無激勵) Lv90':P9(fu=HQ+JS),
 'X5 上版最優 W1(Lv70)':W1,
 '恪于吉版(現行推薦)':V(["card146","card214","card212+2200","card216","card227+2200","card47+2200","card112","card67"],sid=3,gate=4),
}
spec('VX',VX,range(50000,51000),'恪于吉版(現行推薦)')
# 第三輪：龐德星級與銘文、不帶龐德
X1=Q9(b7=ZZJb)
def R9(pd=P1,**kw):return Q9(b7=ZZJb,pd=pd,**kw)
def noPD(ty=TL+JS,b8=ZX):
    v=Q9(b7=ZZJb);lu=v['lineup'];lu=[lu[0].replace(TL,ty.split('#')[0]) if False else 'card146~90'+ty]+lu[2:]+[b8 if b8!=ZX else 'new48~90']
    return dict(v,lineup=lu)
R={'X1 激勵版':X1}
for s in (2,3,4):R[f'R{s} 龐德{s}★幻化']=R9(pd=f'card214@{s}~90'+HH)
R['R4b 龐德4★無銘文']=R9(pd='card214@4~90+0')
R['R5 龐德無銘文']=R9(pd='card214~90+0')
for code,nm in [('+2201','神速'),('+2254','開陽'),('+2251','命運'),('+1998','花魂'),('+2280','巨靈'),('+2301','司命'),('+1999','虎符'),('+2232','魏魂'),('+2245','七殺')]:
    R[f'R龐德{nm}']=R9(pd='card214~90'+code)
R['R20 不帶龐德 童淵貪狼']=noPD()
R['R21 不帶龐德 童淵巨靈']=noPD(ty='+2280#6758')
R['R22 不帶龐德 童淵神速']=noPD(ty='+2201#6758')
R['R23 不帶龐德 童淵穷奇']=noPD(ty='+2281#6758')
spec('R',R,range(40000,40300),'X1 激勵版')
# 第四輪：童淵位置
def TYv(ty=TL+JS,pd=P1,drop_pd=False):
    v=Q9(b7=ZZJb,pd=pd);lu=list(v['lineup']);lu[0]='card146~90'+ty
    if drop_pd:lu=lu[:1]+lu[2:]+['new48~90']
    return dict(v,lineup=lu)
S={'X1 激勵版':X1}
for code,nm in [('','無符文'),('#6806','金戈'),('#6808','雄兵'),('#6759','銳兵'),('#6763','剑魂'),('#6706','灭吳'),('#6752','欺男'),('#6757','天罡符')]:
    S['S 童淵貪狼'+nm]=TYv(ty=TL+code)
for ins,inm in [('+2283','饕餮'),('+2305','金蟾')]:
    for code,nm in [('#6758','假死'),('#6806','金戈'),('','無符')]:
        S[f'S 童淵{inm}{nm} 不帶龐德']=TYv(ty=ins+code,drop_pd=True)
        S[f'S 童淵{inm}{nm} 龐德留著']=TYv(ty=ins+code)
spec('S',S,range(40000,40300),'X1 激勵版')
# 第五輪：張仲景上場代替假死符，童淵符文改攻擊
MW,QN='#6706','#6752'
def T(ty=TL+JS,zn=DD+HQr,xz=JL+HN,fu=JL+JS,zj=DD+JS,zz=None,order='寧戲伏甄',b7=ZZJb,b8=ZX,**kw):
    c={'寧':'new178~90'+zn,'戲':'new167~90'+xz,'伏':'new174~90'+fu,'甄':'card212~90'+zj}
    if zz:c['仲']='new158~90'+zz
    return V(['card146~90'+ty,P1]+[c[k] for k in order]+[b7,b8],**kw)
Tb={'X1 激勵版':X1}
for tyr,tn in [(JS,'假死'),(MW,'灭吳')]:
    Tb[f'T1 仲(豪化娘)換戲 童{tn} 伏甄豪氣符']=T(ty=TL+tyr,fu=JL+HQr,zj=DD+HQr,zz=HQ+HN,order='寧仲伏甄',b7='new167~90'+JL+HN)
    Tb[f'T2 仲(激勵化娘)換戲 童{tn} 伏甄豪氣符']=T(ty=TL+tyr,fu=JL+HQr,zj=DD+HQr,zz=JL+HN,order='寧仲伏甄',b7='new167~90'+JL+HN)
    Tb[f'T3 仲(激勵豪氣符)換伏 童{tn} 甄豪氣符 戲激勵豪氣符']=T(ty=TL+tyr,xz=JL+HQr,zj=DD+HQr,zz=JL+HQr,order='寧戲仲甄',b7='new174~90'+JL+HQr)
    Tb[f'T4 仲(激勵化娘)換甄 童{tn} 伏豪氣符']=T(ty=TL+tyr,fu=JL+HQr,zz=JL+HN,order='寧戲伏仲',b7='card212~90'+DD+HQr)
    Tb[f'T5 仲(激勵豪氣符)換寧 童{tn} 伏甄豪氣符']=T(ty=TL+tyr,fu=JL+HQr,zj=DD+HQr,zz=JL+HQr,order='仲戲伏甄',b7='new178~90'+DD+HQr)
# 張仲景上場但其他假死符保留（只看醫聖加成）
Tb['T6 仲(激勵化娘)換戲 全保留假死']=T(zz=JL+HN,order='寧仲伏甄',b7='new167~90'+JL+HN)
spec('T',Tb,range(40000,40300),'X1 激勵版')
# 第六輪：第 0 格主攻誰來當（積分只算原王＝正對第 0 格）
GX,HWD,ZZ='new181~90','new315~90','new158~90'
ZN9,XZ9,FU9,ZJ9='new178~90','new167~90','new174~90','card212~90'
JW,ZS='+2300','+2295'  # 極武#、斫首*
T4=T(ty=TL+MW,fu=JL+HQr,zz=JL+HN,order='寧戲伏仲',b7='card212~90'+DD+HQr)
def core(xz=JL+HN,fu=JL+HQr,zz=JL+HN,zn=DD+HQr):
    return [ZN9+zn,XZ9+xz,FU9+fu,ZZ+zz]
U={'T4 童淵灭吳 仲換甄':T4,
 'U1 關興主攻(得道灭吳) 不帶童龐':V([GX+DD+MW]+core()+['card212~90'+DD+HQr,ZX,HWD+HQ]),
 'U1b 關興主攻(極武灭吳)':V([GX+JW+MW]+core()+['card212~90'+DD+HQr,ZX,HWD+HQ]),
 'U1c 關興主攻(得道假死)':V([GX+DD+JS]+core()+['card212~90'+DD+HQr,ZX,HWD+HQ]),
 'U1d 關興主攻 甄姬上場換仲':V([GX+DD+JS,ZN9+DD+HQr,XZ9+JL+HN,FU9+JL+JS,ZJ9+DD+JS,ZZ+HQ,ZX,HWD+HQ]),
 'U2 黃舞蝶主攻(豪氣灭吳)':V([HWD+HQ+MW]+core()+['card212~90'+DD+HQr,ZX,GX+HQ]),
 'U2b 黃舞蝶主攻(豪氣假死)':V([HWD+HQ+JS]+core()+['card212~90'+DD+HQr,ZX,GX+HQ]),

 'U4 T4 黃舞蝶(激勵豪氣符)換戲':None,
 'U5 T4 仲改斫首':T(ty=TL+MW,fu=JL+HQr,zz=ZS+HN,order='寧戲伏仲',b7='card212~90'+DD+HQr),
 'U6 T4 後備換關興黃舞蝶':T(ty=TL+MW,fu=JL+HQr,zz=JL+HN,order='寧戲伏仲',b7=GX+HQ,b8=HWD+HQ),
}
def T4sub(slot,gene):
    v=dict(T4);lu=list(v['lineup']);lu[lu.index([g for g in lu if g.startswith(slot)][0])]=gene;return dict(v,lineup=lu)
U['U3 T4 關興(激勵化娘)換戲']=T4sub('new167',GX+JL+HN)
U['U4 T4 黃舞蝶(激勵豪氣符)換戲']=T4sub('new167',HWD+JL+HQr)
spec('U',U,range(40000,40300),'T4 童淵灭吳 仲換甄')
# 第七輪：關興主攻細調
KC,MWg,JH='+2278','+2258','#6763'
def G(gx=JW+MW,slots=None,backs=None,**kw):
    s=slots or core()
    b=backs or ['card212~90'+DD+HQr,ZX,HWD+HQ]
    return V([GX+gx]+s+b,**kw)
W={'U1b 關興極武灭吳':G(),
 'W1 關興極武剑魂符':G(gx=JW+JH),
 'W1b 關興極武欺男':G(gx=JW+QN),
 'W2 關興狂刺灭吳':G(gx=KC+MW),
 'W2b 關興明王灭吳':G(gx=MWg+MW),
 'W2c 關興剑魂銘灭吳':G(gx='+2267'+MW),
 'W3 甄換戲(仲化娘)':G(slots=[ZN9+DD+HQr,ZZ+JL+HN,FU9+JL+HQr,ZJ9+DD+HQr],backs=[XZ9+JL+HN,ZX,HWD+HQ]),
 'W4 甄換寧':G(slots=[ZJ9+DD+HQr,XZ9+JL+HN,FU9+JL+HQr,ZZ+JL+HN],backs=[ZN9+DD+HQr,ZX,HWD+HQ]),
 'W5 甄上場 全假死符(無仲)':G(gx=JW+JS,slots=[ZN9+DD+HQr,XZ9+JL+HN,FU9+JL+JS,ZJ9+DD+JS],backs=[ZZ+HQ,ZX,HWD+HQ]),
 'W6 後備全蜀(張星彩黃舞蝶趙雲)':G(backs=['new13~90'+HQ,ZX,HWD+HQ]),
 'W7 伏激勵假死符(仲在)':G(slots=core(fu=JL+JS)),
 'W8 戲激勵豪氣符(無化娘) 仲化娘':G(slots=core(xz=JL+HQr)),
}
spec('W',W,range(40000,40300),'U1b 關興極武灭吳')
# 第八輪：關興狂刺 + 輔助牌序
cs={'寧':ZN9+DD+HQr,'戲':XZ9+JL+HN,'伏':FU9+JL+HQr,'仲':ZZ+JL+HN}
Y={}
for p in itertools.permutations('寧戲伏仲'):
    Y['狂刺 序'+''.join(p)]=G(gx=KC+MW,slots=[cs[k] for k in p])
Y['Y1 狂刺 伏假死符']=G(gx=KC+MW,slots=core(fu=JL+JS))
Y['Y2 狂刺 鼓舞改石膚']=G(gx=KC+MW,sid=3)
Y['Y3 狂刺 關興金戈']=G(gx=KC+JG)
spec('Y',Y,range(40000,40300),'狂刺 序寧戲伏仲')
SHU=['new13~90'+HQ,ZX,HWD+HQ]
VZ={
 'Z1 關興狂刺版(後備全蜀)':G(gx=KC+MW,backs=SHU),
 'Z2 關興極武版':G(backs=SHU),
 'Z3 童淵版 仲換甄(T4)':T4,
 'Z4 童淵激勵版(X1)':X1,
 '恪于吉版(現行推薦)':VX['恪于吉版(現行推薦)'],
}
spec('VZ',VZ,range(50000,51000),'Z4 童淵激勵版(X1)')
# 第九輪：魔*關羽當主攻手，銘文×符文
SUP=["new178~90+2292#6756","new167~90+2294#6801","new174~90+2294#6756","new158~90+2294#6801"]
BK=["new13~90+2200","card67","new315~90+2200"]
MG={}
for ins,inm in [('+2278','狂刺'),('+2300','極武'),('+2258','明王'),('+2292','得道')]:
    for r,rn in [('#6706','灭吳'),('#6806','金戈'),('#6808','雄兵'),('#6759','銳兵'),('#6756','豪氣'),('#6763','剑魂')]:
        MG[f'魔關羽 {inm}{rn}']=V(['new141~90'+ins+r]+SUP+BK)
MG['關興 狂刺灭吳(第三版)']=V(['new181~90+2278#6706']+SUP+BK)
spec('MG',MG,range(40000,40300),'關興 狂刺灭吳(第三版)')
# 第十輪：伏皇后換關興後的裝備
MGc='new141~90+2278#6706'
def B(zn='+2292#6756',xz='+2294#6801',gx='+2294#6756',zz='+2294#6801',order='寧戲興仲',extra=None):
    c={'寧':'new178~90'+zn,'戲':'new167~90'+xz,'興':'new181~90'+gx,'仲':'new158~90'+zz}
    if extra:c.update(extra)
    return V([MGc]+[c[k] for k in order]+BK)
BB={'B0 伏→關興(掃描版)':B(),
 'B1 戲仲改豪氣符':B(xz='+2294#6756',zz='+2294#6756'),
 'B2 B1+關興得道':B(xz='+2294#6756',zz='+2294#6756',gx='+2292#6756'),
 'B3 B1+關興激勵灭吳':B(xz='+2294#6756',zz='+2294#6756',gx='+2294#6706'),
 'B6 B1+張寧激勵':B(xz='+2294#6756',zz='+2294#6756',zn='+2294#6756'),
 'B7 B1+戲得道':B(xz='+2292#6756',zz='+2294#6756'),
 'B8 B1+仲得道':B(xz='+2294#6756',zz='+2292#6756'),
 'B9 戲→伏(仲化娘)':B(order='寧伏興仲',extra={'伏':'new174~90+2294#6756'}),
 'B10 B1 無鼓舞改石膚':dict(B(xz='+2294#6756',zz='+2294#6756'),sid=3),
}
spec('BB',BB,range(40000,40300),'B0 伏→關興(掃描版)')
BO={}
for p in itertools.permutations('寧戲興仲'):
    BO['戲得道化娘 序'+''.join(p)]=B(xz='+2292#6801',order=''.join(p))
BO['B7 戲得道豪氣符 寧戲興仲']=BB['B7 B1+戲得道']
BO['B0 伏→關興(掃描版)']=BB['B0 伏→關興(掃描版)']
spec('BO',BO,range(40000,40300),'B0 伏→關興(掃描版)')
VE={
 'E1 第五版 魔關羽＋關興':BB['B7 B1+戲得道'],
 'E2 戲仲激勵化娘':BB['B0 伏→關興(掃描版)'],
 'E3 魔關羽＋伏皇后':MG['魔關羽 狂刺灭吳'],
 'E4 第三版 關興主攻':VZ['Z1 關興狂刺版(後備全蜀)'],
 '恪于吉版(現行推薦)':VX['恪于吉版(現行推薦)'],
}
spec('VE',VE,range(50000,51000),'E4 第三版 關興主攻')
