import sys,json
scen=sys.argv[2]; am='1004' in scen
TY,PD,ZJ,DB,HT,JX,WY,XC,GN,YJ="card146","card214","card212","card194+2200","card82","card104","card190","card67","card52","card227"
r=lambda lu:{"lineup":lu,"sid":2,"lvl":60,"gate":5}
V={'A 賈詡6甘寧8|援兵5':r([TY,PD,ZJ,DB,HT,JX,WY,GN]),
   'B 賈詡5華佗6甘寧8|援兵5':r([TY,PD,ZJ,DB,JX,HT,WY,GN]),
   'C A董白明王|援兵5':r([TY,PD,ZJ,"card194",HT,JX,WY,GN]),
   'D B董白明王|援兵5':r([TY,PD,ZJ,"card194",JX,HT,WY,GN]),
   '昨日新隊(于吉6)|援兵5':r([TY,PD,ZJ,DB,HT,YJ,WY,XC])}
if am: V['舊現況隊|預設淨化']={"lineup":["card48","card87","card112","card227","card212","card230","card51","card104"],"sid":None,"lvl":60}
else: V['舊王越首張|預設淨化']={"lineup":["card190","card227","card212","card201","card112","card230","card51","card104"],"sid":None,"lvl":60}
json.dump({"out":"unused","seeds":list(range(int(sys.argv[3]),int(sys.argv[4]))),"control":"A 賈詡6甘寧8|援兵5","scenario":scen,"variants":V},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
