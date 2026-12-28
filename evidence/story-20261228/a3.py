from nh import *
XY,JX,FZ,ZJ_,TF,CD,YY,ZY,WYG,GS,CG,ZH,SMH,MH,SC=71,103,160,2,165,167,44,92,122,227,116,58,175,271,188
F={
'互打：于吉荀彧法正賈詡':[YJ,XY,FZ,JX,ZC,XS,MO],
'互打＋陳武':[YJ,CW,XY,FZ,JX,ZC,XS],
'互打＋鞠義董襲':[YJ,XY,FZ,JY,DX,ZC,XS],
'互打＋沙摩柯先':[MO,YJ,XY,FZ,JX,ZC,XS],
'互打＋曹沖甄姬':[YJ,XY,FZ,JX,ZC,ZJ,XS],
'互打＋曹仁':[YJ,CR,XY,FZ,JX,ZC,XS],
'互打＋張角':[YJ,XY,FZ,JX,ZJ_,XS,ZC],
'反彈：田豐沙摩柯':[YJ,MO,TF,FZ,ZC,XS,XY],
'吞噬：文鴦':[YJ,WYG,XY,FZ,ZC,XS,DX],
'陳到坦':[CD,YJ,MO,FZ,ZC,XS,XY],
'關索':[YJ,GS,MO,FZ,ZC,XS,XY,CG],
'嚴顏':[YJ,YY,FZ,XY,MO,XS,ZC],
'張郃鎮魂':[ZH,YJ,MO,FZ,XY,XS,ZC],
'宋朝':[PD,TY,LB,SC,ZC,XS,ZH],
'宋朝孟獲':[TY,PD,MH,SC,MO,ZC,ZH],
'王越陳武':[WY,CW,YJ,MO,ZC,XS,DX],
'周瑜':[YJ,ZY,MO,DX,ZC,XS,JY],
'基準':[YJ,CW,MO,JY,DX,ZC,XS,ZJ]}
V=[];L=[]
for k,a in F.items():
    if not valid(K,a): print('無效',k,cost(a)); continue
    for s,g in ((8,3),(8,5),(3,3)): V.append((a,s,g)); L.append(k)
run('a3',K,V,80200000,64); o=rep('a3',0,False)
for r in sorted(o,key=key): print('%-12s %d/64 剩%.2f 回%.1f 破牆%d 兵%d起%d 統%d'%(L[r['j']],r['wins'],r['left'],r['rnd'],r['wallbreak'],r['sid'],r['gate'],cost(r['team'])))
