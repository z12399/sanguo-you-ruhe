import sys,json
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
scen=sys.argv[2]; sc=io.read(scen)
roster,index,costs,refs=io.load_sources(sc)
def cost(lu):
    c=json.loads(json.dumps(costs)); S.apply_hypothetical(lu,roster,c)
    return sum(c[g.split('+')[0]]['cost'] for g in lu)
X=["card146","card214","card212","card194+2200","card82+2200","card227","card190","card67"]
L={'X':X,
 'X甄姬豪':["card146","card214","card212+2200","card194+2200","card82+2200","card227","card190","card67"],
 'X于吉豪':["card146","card214","card212","card194+2200","card82+2200","card227+2200","card190","card67"],
 'X董白明王':["card146","card214","card212","card194","card82+2200","card227","card190","card67"],
 'X華佗原銘文':["card146","card214","card212","card194+2200","card82","card227","card190","card67"],
 'X王越于吉對調':["card146","card214","card212","card194+2200","card82+2200","card190","card227","card67"],
 'X董白華佗對調':["card146","card214","card212","card82+2200","card194+2200","card227","card190","card67"],
}
St={'援兵5':(2,5),'援兵4':(2,4),'援兵6':(2,6),'石膚4':(3,4),'石膚5':(3,5),'淨化5':(11,5),'鼓舞4':(5,4),'預設淨化':None}
V={}
for ln,lu in L.items():
    print(ln,cost(lu))
    sts=St if ln=='X' else {'援兵5':(2,5)}
    for sn,s in sts.items():
        v={"lineup":lu,"sid":None if s is None else s[0],"lvl":60}
        if s: v["gate"]=s[1]
        V[f'{ln}|{sn}']=v
json.dump({"out":"unused","seeds":list(range(int(sys.argv[3]),int(sys.argv[4]))),"control":"X|援兵5","scenario":scen,"variants":V},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
