import sys,json,itertools
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
scen=sys.argv[2]; sc=io.read(scen)
roster,index,costs,refs=io.load_sources(sc)
def cost(lu):
    c=json.loads(json.dumps(costs)); S.apply_hypothetical(lu,roster,c)
    return sum(c[g.split('+')[0]]['cost'] for g in lu)
s4={'董白':'card194+2200','孫堅':'card120','徐庶':'card153'}
s6={'左慈':'card230','諸葛果':'card260','于吉':'card227','法正':'card161'}
s7={'李儒':'card112','王越':'card190'}
s8={'張星彩':'card67','鞠義':'card151'}
V={};skipped=[]
for (a,ga),(b,gb),(c,gc),(d,gd) in itertools.product(s4.items(),s6.items(),s7.items(),s8.items()):
    lu=["card146","card214","card212",ga,"card82+2200",gb,gc,gd]
    k=f'{a}/{b}/{c}/{d}'; co=cost(lu)
    if co>166: skipped.append((k,co)); continue
    V[k+'|援兵5']={"lineup":lu,"sid":2,"lvl":60,"gate":5}
json.dump({"out":"unused","seeds":list(range(int(sys.argv[3]),int(sys.argv[4]))),"control":"董白/左慈/李儒/張星彩|援兵5","scenario":scen,"variants":V},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
print(len(V),'skipped',skipped)
