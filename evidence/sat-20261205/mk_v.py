import json
def V(lu,sid,gate=None):
    d={"lineup":lu,"sid":sid,"lvl":60}
    if gate is not None:d["gate"]=gate
    return d
seeds=list(range(67000,68000))
M=['card189','card39','card227+2200','card98','card214','card102','card82','card212']
MW=['card189','card39','card227+2200','card98','card116','card102','card82','card212']
v5={'華佗第7|封印':V(M,15),'華佗第7|復生':V(M,8),'王悅第5|封印':V(MW,15),'王悅第5|復生':V(MW,8),
    '舊推薦 龐德版|淨化':V(['card189','card39','card227+2200','card98','card214','card102','card112','card212'],None)}
json.dump({"out":"unused","seeds":seeds,"control":"華佗第7|封印","scenario":"models/boss-rotation-special1005-scenario-20261102-v2.json","variants":v5},open('outputs/sat/v5-spec.json','w',encoding='utf-8'),ensure_ascii=False)
E=['card189','card214','card39','card227+2200','card94','card82','card102','card212']
def sw(b,i,g): b=list(b);b[i]=g;return b
v15={'新隊|封印起5':V(E,15,5),'新隊|封印預設':V(E,15),'新隊|復生起5':V(E,8,5),
     '王桃第7|封印起5':V(sw(E,6,'card32'),15,5),'紅魔粽第7|封印起5':V(sw(E,6,'card164'),15,5),
     '舊推薦 原序加甄姬|淨化':V(['card189','card112','card39','card227+2200','card98','card87','card102','card212'],None)}
json.dump({"out":"unused","seeds":seeds,"control":"新隊|封印起5","scenario":"models/boss-rotation-saturday1015-scenario-20261101-v1.json","variants":v15},open('outputs/sat/v15-spec.json','w',encoding='utf-8'),ensure_ascii=False)
