import sys,json
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
scen=sys.argv[2]
sc=io.read(scen)
roster,index,costs,refs=io.load_sources(sc)
cards,_,_=S.catalog()
base=["card146","card214","card212","card194+2200","card82+2200","card230","card112","card67"]
def cost(lu):
    c=json.loads(json.dumps(costs))
    try: S.apply_hypothetical(lu,roster,c)
    except Exception as e: return 999
    return sum(c[g.split('+')[0]]['cost'] for g in lu)
best={}
for r in roster['cards']:
    c=r['observed_current_Card14'];row=cards.get(c['id'],{})
    if str(row.get('Rare')) not in('4','5') or c['level']<60: continue
    k=c['id'];key=(c['stars'],c['level'])
    if k not in best or key>best[k][0]: best[k]=(key,r['instance'],row.get('Name'))
used={g.split('+')[0] for g in base}
V={'基準|援兵5':{"lineup":base,"sid":2,"lvl":60,"gate":5}}
n=0
for cid,(key,inst,nm) in best.items():
    if inst in used or cid in (62,157,35,153,26,64,73,110): continue
    for slot in range(3,8):
        for suf in ('','+2200'):
            lu=list(base);lu[slot]=inst+suf
            if cost(lu)>166: continue
            V[f'{nm}{key[0]}★{key[1]}{"豪" if suf else ""}@{slot+1}|援兵5']={"lineup":lu,"sid":2,"lvl":60,"gate":5}
json.dump({"out":"unused","seeds":list(range(int(sys.argv[3]),int(sys.argv[4]))),"control":"基準|援兵5","scenario":scen,"variants":V},open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
print(len(best),len(V))
