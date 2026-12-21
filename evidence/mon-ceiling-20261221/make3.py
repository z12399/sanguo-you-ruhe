import json,sys
sc,out,extra=sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else ''
B=['new164~90+2278#6705','new155~90+2278#6705','new178~90+2292#6756','new174~90+2294#6756','new181~90+2294#6756']
def r(l,i,rune):l=l[:];l[i]=l[i].rsplit('#',1)[0]+rune;return l
V=lambda l:{"lineup":l,"sid":5,"lvl":60,"gate":4}
v={"B 基準":V(B),
 "伏關假死":V(r(r(B,3,'#6758'),4,'#6758')),
 "寧伏關假死":V(r(r(r(B,2,'#6758'),3,'#6758'),4,'#6758')),
 "果假死":V(r(B,1,'#6758')),
 "全員假死(卑除外)":V(r(r(r(r(B,1,'#6758'),2,'#6758'),3,'#6758'),4,'#6758')),
 "果巨靈滅蜀+寧伏關假死":V(r(r(r(['new164~90+2278#6705','new155~90+2280#6705']+B[2:],2,'#6758'),3,'#6758'),4,'#6758')),
}
json.dump({"scenario":f"models/boss-rotation-special{sc}-scenario-20261102-v2.json","seeds":list(range(32000,32300)),"workers":3,"control":"B 基準","variants":v},open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
