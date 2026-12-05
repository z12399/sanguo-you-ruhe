import json,sys
NM={2:'援兵',8:'復生',15:'封印'}
def mk(out,scen,variants,ctrl,seeds,sids=(8,)):
    V={}
    for k,lu in variants.items():
        for s in sids: V[f'{k}|{NM[s]}']={"lineup":lu,"sid":s,"lvl":60}
    json.dump({"out":"unused","seeds":seeds,"control":ctrl,"scenario":scen,"variants":V},open(out,'w',encoding='utf-8'),ensure_ascii=False)
    print(len(V))
S5='models/boss-rotation-special1005-scenario-20261102-v2.json'
B=['card189','card39','card227+2200','card98','card214','card102','card82','card212']
def sw(b,i,g): b=list(b);b[i]=g;return b
v={'龐德版(李儒)':['card189','card39','card227+2200','card98','card214','card102','card112','card212'],
   '華佗第7':B,'華佗+呂布第5':sw(B,4,'card192'),'華佗+王悅第5':sw(B,4,'card116'),
   '華佗+王悅第2':sw(B,1,'card116'),'華佗+小喬第6':sw(B,5,'card94'),'華佗+呂布5+王悅2':sw(sw(B,4,'card192'),1,'card116')}
if 'f5' in sys.argv: mk('outputs/sat/f5-spec.json',S5,v,'華佗第7|復生',list(range(63000,63300)),(8,15,2))
S15='models/boss-rotation-saturday1015-scenario-20261101-v1.json'
E=['card189','card112','card39','card227+2200','card98','card82','card102','card212']
v15={'原序加甄姬':['card189','card112','card39','card227+2200','card98','card87','card102','card212'],
   '華佗第6':E,'華佗+呂布第2':sw(E,1,'card192'),'華佗+龐德第2':sw(E,1,'card214'),'華佗+小喬第5':sw(E,4,'card94'),
   '華佗+呂布2+小喬5':sw(sw(E,1,'card192'),4,'card94'),'華佗+龐德2+小喬5':sw(sw(E,1,'card214'),4,'card94'),
   '華佗+辛憲英第7':sw(E,6,'card232')}
if 'f15' in sys.argv: mk('outputs/sat/f15-spec.json',S15,v15,'華佗第6|復生',list(range(63000,63300)),(8,15,2))
v5b={'華佗第7':B,
 '晚場結構':['card189','card214','card39','card227+2200','card94','card82','card102','card212'],
 '晚場結構(曹操6華佗7)':['card189','card214','card39','card227+2200','card94','card102','card82','card212'],
 '小喬換廖化':['card189','card39','card227+2200','card94','card214','card102','card82','card212'],
 '龐德第2廖化留':['card189','card214','card39','card227+2200','card98','card102','card82','card212'],
 '龐德第2+王悅第5':['card189','card214','card39','card227+2200','card116','card102','card82','card212'],
 '華佗+王悅第5':sw(B,4,'card116')}
if 'g5' in sys.argv: mk('outputs/sat/g5-spec.json',S5,v5b,'華佗第7|復生',list(range(64000,64300)),(8,15,2))
