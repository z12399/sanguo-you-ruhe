import sys,json
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
scen=sys.argv[2]; sc=io.read(scen)
roster,index,costs,refs=io.load_sources(sc)
def cost(lu):
    c=json.loads(json.dumps(costs)); S.apply_hypothetical(lu,roster,c)
    return sum(c[g.split('+')[0]]['cost'] for g in lu)
TY,PD,ZJ,DB,HT,JX,WY,XC,GN,XX,YJ="card146","card214","card212","card194+2200","card82","card104","card190","card67","card52","card232+2200","card227"
L={'Y':[TY,PD,ZJ,DB,HT,JX,WY,XC],
   'Y甘寧8':[TY,PD,ZJ,DB,HT,JX,WY,GN],
   'Y辛憲英5':[TY,PD,ZJ,DB,XX,JX,WY,XC],
   'Y辛憲英4':[TY,PD,ZJ,XX,HT,JX,WY,XC],
   'Y辛憲英7甘寧8':[TY,PD,ZJ,DB,HT,JX,XX,GN],
   'Y于吉換王越':[TY,PD,ZJ,DB,HT,JX,YJ,XC],
   'Y于吉5':[TY,PD,ZJ,DB,YJ,JX,WY,XC],
   'Y華佗賈詡對調':[TY,PD,ZJ,DB,JX,HT,WY,XC],
   'Y董白明王':[TY,PD,ZJ,"card194",HT,JX,WY,XC],
   'Y甘寧8董白明王':[TY,PD,ZJ,"card194",HT,JX,WY,GN]}
St={'援兵5':(2,5)}
V={}
for k,lu in L.items():
    c=cost(lu)
    if c>166: print('skip',k,c); continue
    V[k+'|援兵5']={"lineup":lu,"sid":2,"lvl":60,"gate":5}
for sn,(sid,g) in {'援兵4':(2,4),'援兵6':(2,6),'石膚4':(3,4),'鼓舞4':(5,4),'復生5':(8,5),'淨化5':(11,5),'修葺5':(12,5)}.items():
    V['Y甘寧8|'+sn]={"lineup":L['Y甘寧8'],"sid":sid,"lvl":60,"gate":g}
V['Y甘寧8|預設淨化']={"lineup":L['Y甘寧8'],"sid":None,"lvl":60}
json.dump({"out":"unused","seeds":list(range(int(sys.argv[3]),int(sys.argv[4]))),"control":"Y|援兵5","scenario":scen,"variants":V},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
print(len(V))
