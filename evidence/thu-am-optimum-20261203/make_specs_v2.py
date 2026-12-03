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
