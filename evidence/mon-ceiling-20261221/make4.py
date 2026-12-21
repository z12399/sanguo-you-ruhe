import json,sys
sc,out=sys.argv[1],sys.argv[2]
BEI='new164~90+2278#6705'; GY='new141~90+2278#6705'
NING='new178~90+2292#6756'; FU='new174~90+2294#6756'; GX='new181~90+2294#6756'
def r(g,rune):return g.rsplit('#',1)[0]+rune
V=lambda l:{"lineup":l,"sid":5,"lvl":60,"gate":4}
M=[BEI,GY,NING,FU,GX]
DB='new153~90+2278#6705'; ZGG='new155~90+2278#6705'; CY='new183~90+2294#6756'; SLY='new180~90+2294#6756'
v={"B 卑果寧伏關":V([BEI,ZGG,NING,FU,GX]),
 "M 卑魔關寧伏關興":V(M),
 "M 輔助假死":V([BEI,GY,r(NING,'#6758'),r(FU,'#6758'),r(GX,'#6758')]),
 "M 魔關羽狂刺豪氣符":V([BEI,r(GY,'#6756')]+M[2:]),
 "M 魔關羽豪氣滅蜀":V([BEI,'new141~90+2200#6705']+M[2:]),
 "M 第5張曹嬰":V(M[:4]+[CY]),
 "M 第5張孫魯育":V(M[:4]+[SLY]),
 "M 第5張諸葛果":V(M[:4]+[ZGG]),
 "M+後備董白諸葛果":V(M+[DB,ZGG]),
 "M+後備董白諸葛果曹嬰":V(M+[DB,ZGG,CY]),
}
json.dump({"scenario":f"models/boss-rotation-special{sc}-scenario-20261102-v2.json","seeds":list(range(32000,32300)),"workers":3,"control":"M 卑魔關寧伏關興","variants":v},open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
