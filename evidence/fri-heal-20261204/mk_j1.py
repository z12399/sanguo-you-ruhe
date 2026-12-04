import sys,json
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
scen=sys.argv[2]; sc=io.read(scen)
roster,index,costs,refs=io.load_sources(sc)
def cost(lu):
    c=json.loads(json.dumps(costs)); S.apply_hypothetical(lu,roster,c)
    return sum(c[g.split('+')[0]]['cost'] for g in lu)
X=["card146","card214","card212","card194+2200","card82","card227","card190","card67"]
N=['童淵','龐德','甄姬','董白','華佗','于吉','王越','張星彩']
J='card104'
L={'X':X}
for k in range(2,8): L[f'賈詡換{N[k]}@{k+1}']=X[:k]+[J]+X[k+1:]
L['賈詡插第4(去張星彩)']=X[:3]+[J]+X[3:7]
L['賈詡插第3(去張星彩)']=X[:2]+[J]+X[2:7]
L['賈詡首張(去王越)']=[J]+X[:6]+[X[7]]
L['賈詡插第2(去王越)']=[X[0],J]+X[1:6]+[X[7]]
L['舊現況隊']=["card48","card87","card112","card227","card212","card230","card51","card104"]
V={}
for k,lu in L.items():
    c=cost(lu)
    if c>166: print('skip',k,c); continue
    V[k+('|預設淨化' if k=='舊現況隊' else '|援兵5')]={"lineup":lu,"sid":None if k=='舊現況隊' else 2,"lvl":60,**({} if k=='舊現況隊' else {"gate":5})}
json.dump({"out":"unused","seeds":list(range(int(sys.argv[3]),int(sys.argv[4]))),"control":"X|援兵5","scenario":scen,"variants":V},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
print(len(V))
