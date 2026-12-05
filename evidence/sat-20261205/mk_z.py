"""晚場無封印複驗：王桃版／徐庶版 × 復生預設、復生起5、淨化，另一批 1000 條種子。"""
import json
E=['card189','card214','card39','card227+2200','card94','card82','card32','card212']
X=['card189','card214','card39','card227+2200','card94','card82','card153','card212']
v={}
for nm,lu in(('王桃第7',E),('徐庶第7',X)):
    v[f'{nm}|復生預設']={"lineup":lu,"sid":8,"lvl":60}
    v[f'{nm}|復生起5']={"lineup":lu,"sid":8,"lvl":60,"gate":5}
    v[f'{nm}|淨化預設']={"lineup":lu,"sid":11,"lvl":60}
json.dump({"out":"unused","seeds":list(range(69100,70100)),"control":"王桃第7|復生預設","scenario":"models/boss-rotation-saturday1015-scenario-20261101-v1.json","variants":v},open('outputs/sat/z15-spec.json','w',encoding='utf-8'),ensure_ascii=False)
