import json,sys
sc,out=sys.argv[1],sys.argv[2]
BEI='new164~90+2278#6705'; GY='new141~90+2278#6705'; GYF='new141~90+2278#6801'
NING='new178~90+2292#6756'; FU='new174~90+2294#6756'; GX='new181~90+2294#6756'
XQ='new22~90+2211'; XQ0='new22~90+2200'
V=lambda l:{"lineup":l,"sid":5,"lvl":60,"gate":4}
v={"M":V([BEI,GY,NING,FU,GX]),
 "M 魔關羽化娘":V([BEI,GYF,NING,FU,GX]),
 "小喬+弓兵緩速":V([BEI,GY,XQ0,"card137",NING,FU,GX]),
 "小喬豪氣第3張":V([BEI,GY,XQ0,NING,FU,GX]),
 "小喬豪氣第3張+化娘":V([BEI,GYF,XQ0,NING,FU,GX]),
 "小喬豪氣第6張":V([BEI,GY,NING,FU,GX,XQ0]),
}
json.dump({"scenario":f"models/boss-rotation-special{sc}-scenario-20261102-v2.json","seeds":list(range(33000,33300)),"workers":3,"control":"M","variants":v},open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
