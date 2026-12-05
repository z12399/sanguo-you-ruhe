"""晚場實戰隊（無封印）：復生／淨化 各施放設定，1000 條。"""
import json
def V(lu,sid,gate=None):
    d={"lineup":lu,"sid":sid,"lvl":60}
    if gate is not None:d["gate"]=gate
    return d
E=['card189','card214','card39','card227+2200','card94','card82','card32','card212']
v={'封印起5(參考)':V(E,15,5)}
for nm,sid in(('復生',8),('淨化',11)):
    v[f'{nm}|預設']=V(E,sid)
    for g in(1,3,4,5,8):v[f'{nm}|設{g}']=V(E,sid,g)
v['不帶指定(預設兵法)']=V(E,None)
json.dump({"out":"unused","seeds":list(range(67000,68000)),"control":"復生|預設","scenario":"models/boss-rotation-saturday1015-scenario-20261101-v1.json","variants":v},open('outputs/sat/n15-spec.json','w',encoding='utf-8'),ensure_ascii=False)
