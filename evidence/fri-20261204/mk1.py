import json,sys
L={
 '現況隊(張太)':["card48","card87","card112","card227","card212","card230","card51","card104"],
 '現況隊于吉豪':["card48","card87","card112","card227+2200","card212","card230","card51","card104"],
 '華佗版':["card48","card201","card112","card227","card212","card230","card51","card104"],
 '王越首張':["card190","card227","card212","card201","card112","card230","card51","card104"],
 '王越首張于吉豪':["card190","card227+2200","card212","card201","card112","card230","card51","card104"],
 '原牌序(晚舊)':["card227","card201","card112","card48","card230","card212","card51","card104"],
 '恪于吉版':["card146","card214","card212+2200","card216","card227+2200","card47+2200","card112","card67"],
 '左慈董白版':["card146","card214","card212","card194+2200","card82+2200","card230","card112","card67"],
}
S={'預設淨化':None,'鼓舞4':(5,4),'石膚4':(3,4),'援兵5':(2,5),'淨化5':(11,5)}
V={}
for ln,lu in L.items():
    for sn,s in S.items():
        v={"lineup":lu,"sid":None if s is None else s[0],"lvl":60}
        if s: v["gate"]=s[1]
        V[f'{ln}|{sn}']=v
scen=sys.argv[2]
json.dump({"out":"unused","seeds":list(range(int(sys.argv[3]),int(sys.argv[4]))),"control":"現況隊(張太)|預設淨化","scenario":scen,"variants":V},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
