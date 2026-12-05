import json,sys
NM={8:'復生',15:'封印',2:'援兵'}
def mk(out,scen,lu,ctrl,seeds,sids,gates):
    V={}
    for s in sids:
        for g in gates:
            d={"lineup":lu,"sid":s,"lvl":60}
            if g is not None:d["gate"]=g
            V[f'{NM[s]}|起{g if g is not None else "預設"}']=d
    json.dump({"out":"unused","seeds":seeds,"control":ctrl,"scenario":scen,"variants":V},open(out,'w',encoding='utf-8'),ensure_ascii=False)
G=(None,2,4,5,6,7,9)
mk('outputs/sat/q5-spec.json','models/boss-rotation-special1005-scenario-20261102-v2.json',
   ['card189','card39','card227+2200','card98','card214','card102','card82','card212'],'封印|起預設',list(range(66000,66300)),(15,8),G)
mk('outputs/sat/q15-spec.json','models/boss-rotation-saturday1015-scenario-20261101-v1.json',
   ['card189','card214','card39','card227+2200','card94','card82','card102','card212'],'封印|起預設',list(range(66000,66300)),(15,8),G)
