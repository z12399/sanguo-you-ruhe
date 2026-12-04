import sys,json
scen=sys.argv[2]; am='1004' in scen
X=["card146","card214","card212","card194+2200","card82","card227","card190","card67"]
V={'新隊(華佗冥陣)|援兵5':{"lineup":X,"sid":2,"lvl":60,"gate":5},
 '新隊 華佗豪氣|援兵5':{"lineup":X[:4]+["card82+2200"]+X[5:],"sid":2,"lvl":60,"gate":5},
 '新隊 于吉豪氣|援兵5':{"lineup":X[:5]+["card227+2200"]+X[6:],"sid":2,"lvl":60,"gate":5},
 '新隊 董白明王|援兵5':{"lineup":X[:3]+["card194"]+X[4:],"sid":2,"lvl":60,"gate":5},
 '週四左慈董白版原樣|鼓舞4':{"lineup":["card146","card214","card212","card194+2200","card82+2200","card230","card112","card67"],"sid":5,"lvl":60,"gate":4},
}
if am: V['舊推薦 現況隊|預設淨化']={"lineup":["card48","card87","card112","card227","card212","card230","card51","card104"],"sid":None,"lvl":60}
else: V['舊推薦 王越首張|預設淨化']={"lineup":["card190","card227","card212","card201","card112","card230","card51","card104"],"sid":None,"lvl":60}
json.dump({"out":"unused","seeds":list(range(int(sys.argv[3]),int(sys.argv[4]))),"control":"新隊(華佗冥陣)|援兵5","scenario":scen,"variants":V},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
