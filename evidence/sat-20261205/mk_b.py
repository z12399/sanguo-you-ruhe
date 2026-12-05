import json,sys
NM={1:'雷暴',2:'援兵',3:'石膚',4:'破魔',5:'鼓舞',6:'骨刺',7:'爆破',8:'復生',9:'毀滅',10:'術鏡',11:'淨化',12:'修葺',13:'禁言',14:'繳械',15:'封印',16:'暈眩'}
def mk(out,scen,ctrl_name,base,extra,seeds):
    V={ctrl_name:{"lineup":base,"sid":None}}
    for k,lu in extra.items(): V[k]={"lineup":lu,"sid":None}
    for sid in range(1,17):
        if sid==11: continue
        V[f'{ctrl_name}|{NM[sid]}60']={"lineup":base,"sid":sid,"lvl":60}
    json.dump({"out":"unused","seeds":seeds,"control":ctrl_name,"scenario":scen,"variants":V},open(out,'w',encoding='utf-8'),ensure_ascii=False)
seeds=list(range(60000,60200))
b5=['card189','card39','card227+2200','card98','card214','card102','card112','card212']
mk('outputs/sat/b5-spec.json','models/boss-rotation-special1005-scenario-20261102-v2.json','龐德版',b5,
   {'王桃第7張':['card189','card39','card227+2200','card98','card214','card102','card32','card212']},seeds)
b15=['card189','card112','card39','card227+2200','card98','card87','card102','card212']
mk('outputs/sat/b15-spec.json','models/boss-rotation-saturday1015-scenario-20261101-v1.json','原序加甄姬',b15,
   {'呂布第6張':['card189','card112','card39','card227+2200','card98','card192','card102','card212'],
    '龐德第6張':['card189','card112','card39','card227+2200','card98','card214','card102','card212']},seeds)
