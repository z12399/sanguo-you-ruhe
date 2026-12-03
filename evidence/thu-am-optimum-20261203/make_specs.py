import json,sys
def spec(name,variants,seeds,control):
    json.dump({"out":"unused","seeds":list(seeds),"control":control,
      "scenario":"models/boss-rotation-special1003-scenario-20261102-v2.json","variants":variants},
      open(f'outputs/thu-opt/{name}-spec.json','w',encoding='utf-8'),ensure_ascii=False)
def V(lineup,sid=5,gate=4,lvl=60):return {"lineup":lineup,"sid":sid,"lvl":lvl,"gate":gate}
TY,PD,ZJ,MT,HT,ZC3,LR,ZX='card146','card214','card212','card106','card82','card230','card112','card67'
FU='new174~70'
A={
 "A0 伏換華佗":V([TY,PD,ZJ,MT+'+2200',FU+'+2200',ZC3,LR,ZX]),
 "A1 A0+甄姬符豪氣":V([TY,PD,ZJ+'#6756',MT+'+2200',FU+'+2200',ZC3,LR,ZX]),
 "A2 伏換馬騰":V([TY,PD,ZJ,FU+'+2200',HT+'+2200',ZC3,LR,ZX]),
 "A3 A2+甄姬符豪氣":V([TY,PD,ZJ+'#6756',FU+'+2200',HT+'+2200',ZC3,LR,ZX]),
 "A4 A3+左慈5星":V([TY,PD,ZJ+'#6756',FU+'+2200',HT+'+2200','new64~70+2241',LR,ZX]),
 "A5 A4+假死符":V([TY+'#6758',PD,ZJ+'#6756',FU+'+2200#6758',HT+'+2200#6758','new64~70+2241#6758',LR,ZX]),
 "A6 A5甄姬豪氣銘+假死符":V([TY+'#6758',PD,ZJ+'+2200#6758',FU+'+2200#6758',HT+'+2200#6758','new64~70+2241#6758',LR,ZX]),
}
spec('A',A,range(40000,40300),"A0 伏換華佗")
JS='#6758'
TYj=TY+JS; ZJh=ZJ+'+2200'+JS; FUh=FU+'+2200'+JS; HTh=HT+'+2200'+JS; ZCh='new64~70+2241'+JS
def six(fifth=HTh,ty=TYj,zj=ZJh,fu=FUh,zc=ZCh):return [ty,PD,zj,fu,fifth,zc,LR,ZX]
B={}
for sid,gate,name in [(2,5,'援兵5'),(3,4,'石膚4'),(5,4,'鼓舞4'),(11,4,'淨化4'),(13,4,'禁言4'),(14,4,'繳械4'),(15,4,'封印4'),(16,4,'暈眩4')]:
    B['A6|'+name]=V(six(),sid=sid,gate=gate)
for cid,nm in [(178,'張寧'),(180,'孫魯育'),(177,'周處'),(179,'臧霸'),(167,'戲志才'),(155,'諸葛果')]:
    B[f'華佗→{nm}|鼓舞4']=V(six(fifth=f'new{cid}~70+2200'+JS))
B['左慈悟法+假死|鼓舞4']=V(six(zc='new64~70+2253'+JS))
B['伏皇后悟法+符豪氣|鼓舞4']=V(six(fu=FU+'+2253#6756'))
B['全員80|鼓舞4']=V([TYj,PD,'card212~80+2200'+JS,'new174~80+2200'+JS,'card82~80+2200'+JS,'new64~80+2241'+JS,LR,ZX])
spec('B',B,range(40000,40300),'A6|鼓舞4')
ZN='new178~70'; XZ='new167~70'; SLY='new180~70'
ZNh=ZN+'+2200'+JS; XZh=XZ+'+2200'+JS
C={
 'Z0|鼓舞4':V(six(fifth=ZNh)),
 'Z0|援兵5':V(six(fifth=ZNh),sid=2,gate=5),
 'Z0|石膚4':V(six(fifth=ZNh),sid=3),
 'C1 張寧悟法+符豪氣':V(six(fifth=ZN+'+2253#6756')),
 'C2 左慈→戲志才':V(six(fifth=ZNh,zc=XZh)),
 'C3 伏皇后→戲志才':V(six(fifth=ZNh,fu=XZh)),
 'C4 左慈→孫魯育':V(six(fifth=ZNh,zc=SLY+'+2200'+JS)),
 'C5 無伏 全悟法假死':V([TYj,PD,ZJ+'+2253'+JS,ZN+'+2253'+JS,XZ+'+2253'+JS,ZCh,LR,ZX]),
 'C6 無伏 甄姬悟法假死':V([TYj,PD,ZJ+'+2253'+JS,ZNh,XZh,ZCh,LR,ZX]),
 'C7 張寧排伏前':V([TYj,PD,ZJh,ZNh,FUh,ZCh,LR,ZX]),
 'C8 張寧排甄姬前':V([TYj,PD,ZNh,ZJh,FUh,ZCh,LR,ZX]),
 'C9 全員80':V([TYj,PD,'card212~80+2200'+JS,'new174~80+2200'+JS,'new178~80+2200'+JS,'new64~80+2241'+JS,LR,ZX]),
 'C10 左慈悟法+假死':V(six(fifth=ZNh,zc='new64~70+2253'+JS)),
 'C11 伏皇后悟法+符豪氣':V(six(fifth=ZNh,fu=FU+'+2253#6756')),
}
spec('C',C,range(40000,40300),'Z0|鼓舞4')
import itertools
core={'甄':ZJh,'伏':FUh,'寧':ZNh,'戲':XZh}
D={}
for p in itertools.permutations('甄伏寧戲'):
    D['序'+''.join(p)]=V([TYj,PD]+[core[k] for k in p]+[LR,ZX])
def d0(**kw):
    c=dict(core,**kw);return V([TYj,PD,c['甄'],c['伏'],c['寧'],c['戲'],LR,ZX])
D['D1 寧悟法符豪']=d0(寧=ZN+'+2253#6756')
D['D2 戲悟法符豪']=d0(戲=XZ+'+2253#6756')
D['D3 甄悟法符豪']=d0(甄=ZJ+'+2253#6756')
D['D4 寧甄悟法符豪']=d0(寧=ZN+'+2253#6756',甄=ZJ+'+2253#6756')
D['D7 伏→孫魯育']=d0(伏=SLY+'+2200'+JS)
D['D9 全員80']=V([TYj,PD,'card212~80+2200'+JS,'new174~80+2200'+JS,'new178~80+2200'+JS,'new167~80+2200'+JS,LR,ZX])
D['C4 左慈→孫魯育']=C['C4 左慈→孫魯育']
spec('D',D,range(40000,40300),'序甄伏寧戲')
def e0(sid=5,gate=4,**kw):
    c=dict(core,**kw);return V([TYj,PD,c['寧'],c['戲'],c['伏'],c['甄'],LR,ZX],sid=sid,gate=gate)
E={
 'E0 寧戲伏甄|鼓舞4':e0(),
 'E0|鼓舞3':e0(gate=3),'E0|鼓舞5':e0(gate=5),'E0|援兵5':e0(sid=2,gate=5),'E0|石膚4':e0(sid=3),
 'E1 寧悟法符豪':e0(寧=ZN+'+2253#6756'),
 'E2 戲悟法符豪':e0(戲=XZ+'+2253#6756'),
 'E3 寧戲悟法符豪':e0(寧=ZN+'+2253#6756',戲=XZ+'+2253#6756'),
 'E4 全員80':V([TYj,PD,'new178~80+2200'+JS,'new167~80+2200'+JS,'new174~80+2200'+JS,'card212~80+2200'+JS,LR,ZX]),
 'E5 寧悟法符豪 全員80':V([TYj,PD,'new178~80+2253#6756','new167~80+2200'+JS,'new174~80+2200'+JS,'card212~80+2200'+JS,LR,ZX]),
 'P1 寧得道*符豪':e0(寧=ZN+'+2292#6756'),
 'P2 寧妖智#符豪':e0(寧=ZN+'+2276#6756'),
 'P3 戲得道*符豪':e0(戲=XZ+'+2292#6756'),
}
spec('E',E,range(40000,40300),'E0 寧戲伏甄|鼓舞4')
ZNw=ZN+'+2253#6756'; XZw=XZ+'+2253#6756'; SLYh=SLY+'+2200'+JS
def f0(n=ZNw,x=XZw,b7=LR,b8=ZX,order='寧戲伏甄'):
    c={'寧':n,'戲':x,'伏':FUh,'甄':ZJh};return V([TYj,PD]+[c[k] for k in order]+[b7,b8])
F={
 'F0 E3':f0(),
 'F1 寧戲悟法假死':f0(n=ZN+'+2253'+JS,x=XZ+'+2253'+JS),
 'F2 寧悟法假死':f0(n=ZN+'+2253'+JS),
 'F3 後備孫魯育+張星彩':f0(b7=SLYh),
 'F4 後備孫魯育+李儒':f0(b7=SLYh,b8=LR),
 'F5 後備戲志才+孫魯育':f0(b7='new167~70+2200'+JS,b8=SLYh),
 'F6 後備張寧+孫魯育':f0(b7='new178~70+2200'+JS,b8=SLYh),
 'F7 序伏戲寧甄':f0(order='伏戲寧甄'),
 'F8 序伏寧戲甄':f0(order='伏寧戲甄'),
 'F9 序寧伏戲甄':f0(order='寧伏戲甄'),
}
spec('F',F,range(40000,40300),'F0 E3')
YX='#6762'
def f0(n=ZNw,x=XZw,b7=LR,b8=ZX,order='寧戲伏甄',pd=PD):
    c={'寧':n,'戲':x,'伏':FUh,'甄':ZJh};return V([TYj,pd]+[c[k] for k in order]+[b7,b8])
SLYy=SLY+'+2200'+YX
F={
 'F0 E3':f0(),
 'F1 寧戲悟法假死':f0(n=ZN+'+2253'+JS,x=XZ+'+2253'+JS),
 'F2 寧悟法假死':f0(n=ZN+'+2253'+JS),
 'F2b 龐德無銘文':f0(pd=PD+'+0'),
 'F3 後備孫魯育+張星彩':f0(b7=SLYy),
 'F4 後備孫魯育+李儒':f0(b7=SLYy,b8=LR+YX),
 'F5 後備戲志才+孫魯育':f0(b7='new167~70+2200'+YX,b8=SLYy,pd=PD+'+0'),
 'F6 後備張寧+孫魯育':f0(b7='new178~70+2200'+YX,b8=SLYy,pd=PD+'+0'),
 'F7 序伏戲寧甄':f0(order='伏戲寧甄'),
 'F8 序伏寧戲甄':f0(order='伏寧戲甄'),
 'F9 序寧伏戲甄':f0(order='寧伏戲甄'),
}
spec('F',F,range(40000,40300),'F0 E3')
def g0(ty=TYj,n=ZNw,x=XZw,fu=FUh,zj=ZJh,order='寧戲伏甄'):
    c={'寧':n,'戲':x,'伏':fu,'甄':zj};return V([ty,PD]+[c[k] for k in order]+[LR,ZX])
G={
 'G0 E3':g0(),
 'G2 伏→孫魯育':g0(fu=SLY+'+2200'+JS),
 'G5a 童淵符滅吳':g0(ty=TY+'#6706'),
 'G5b 童淵符欺男':g0(ty=TY+'#6752'),
 'G5c 童淵符銳兵':g0(ty=TY+'#6759'),
 'G5d 童淵無符':g0(ty=TY),
 'G10 伏→張寧2(同名)':g0(fu=ZNw),
 'G10b 戲→張寧2(同名)':g0(x=ZNw),
 'G12 甄悟法假死':g0(zj=ZJ+'+2253'+JS),
 'G13 伏悟法假死':g0(fu=FU+'+2253'+JS),
}
spec('G',G,range(40000,40300),'G0 E3')
H={'G0 E3':G['G0 E3']}
for p in itertools.permutations('寧戲伏甄'):
    H['甄悟假 序'+''.join(p)]=g0(zj=ZJ+'+2253'+JS,order=''.join(p))
spec('H',H,range(40000,40300),'G0 E3')
ZJw=ZJ+'+2253#6756'
I={
 'G0 E3':G['G0 E3'],
 'I1 甄悟豪 李儒先':g0(zj=ZJw),
 'I2 甄悟豪 張星彩先':V([TYj,PD,ZNw,XZw,FUh,ZJw,ZX,LR]),
 'I3 甄悟假 寧伏戲甄':H['甄悟假 序寧伏戲甄'],
 'I4 甄悟假 寧伏戲甄|鼓舞3':dict(H['甄悟假 序寧伏戲甄'],gate=3),
}
spec('I',I,range(40000,40300),'G0 E3')
VAL={
 'V1 穩定版(甄豪假 寧戲伏甄)':G['G0 E3'],
 'V2 高均值版(甄悟假 寧伏戲甄)':H['甄悟假 序寧伏戲甄'],
 'V3 甄悟假 寧戲伏甄':H['甄悟假 序寧戲伏甄'],
 'Z0 張寧左慈版':C['Z0|鼓舞4'],
 'A0 左慈伏皇后版(舊假設最佳)':A['A0 伏換華佗'],
 '恪于吉版(現行推薦)':V(["card146","card214","card212+2200","card216","card227+2200","card47+2200","card112","card67"],sid=3,gate=4),
}
spec('V',VAL,range(50000,51000),'恪于吉版(現行推薦)')
ZNp=ZN+'+2200'; XZp=XZ+'+2200'
J={
 'G0 E3':G['G0 E3'],
 'J1 無符文 童淵貪狼':V([TY,PD,ZNp,XZp,FU+'+2200',ZJ+'+2200',LR,ZX]),
 'J2 無符文 童淵假死銘 不帶龐德':V([TY+'+2205',ZNp,XZp,FU+'+2200',ZJ+'+2200',LR,ZX,'card47']),
 'J3 無符文 童淵貪狼 寧戲悟法':V([TY,PD,ZN+'+2253',XZ+'+2253',FU+'+2200',ZJ+'+2200',LR,ZX]),
}
spec('J',J,range(40000,40300),'G0 E3')
XZf=XZ+'+2200#6801'
K={
 'V2':H['甄悟假 序寧伏戲甄'],
 'V1':G['G0 E3'],
 'K1 V2戲豪氣銘+化娘符':g0(zj=ZJ+'+2253'+JS,x=XZf,order='寧伏戲甄'),
 'K2 V1戲豪氣銘+化娘符':g0(x=XZf),
}
spec('K',K,range(40000,40300),'V1')
L={'K1':K['K1 V2戲豪氣銘+化娘符']}
for p in itertools.permutations('寧戲伏甄'):
    L['化娘 序'+''.join(p)]=g0(zj=ZJ+'+2253'+JS,x=XZf,order=''.join(p))
spec('L',L,range(40000,40300),'K1')
VF={
 'W1 化娘版 寧戲伏甄':L['化娘 序寧戲伏甄'],
 'W2 化娘版 戲寧伏甄':L['化娘 序戲寧伏甄'],
 'W3 化娘版 寧戲甄伏':L['化娘 序寧戲甄伏'],
 'K1 化娘版 寧伏戲甄':L['K1'],
 'V2 甄悟假 寧伏戲甄':VAL['V2 高均值版(甄悟假 寧伏戲甄)'],
 'V1 甄豪假 寧戲伏甄':VAL['V1 穩定版(甄豪假 寧戲伏甄)'],
 'J3 無符文':J['J3 無符文 童淵貪狼 寧戲悟法'],
 '恪于吉版(現行推薦)':VAL['恪于吉版(現行推薦)'],
}
spec('VF',VF,range(50000,51000),'恪于吉版(現行推薦)')
