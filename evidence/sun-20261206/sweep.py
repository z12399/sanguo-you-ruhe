"""單格全卡掃描（可變張數）：base 每一格換成持有的每張卡，並在每個位置插入（張數<8 時）。
持有卡 Rare>=3、等級>=60，同卡取最高星級；統率<=166。
用法：sweep.py 輸出spec 場景 '基準JSON陣列' 起始種子 結束種子 [sid|-] [gate]"""
import sys,json
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
out,scen,base,a,b=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
sid=int(sys.argv[6]) if len(sys.argv)>6 and sys.argv[6]!='-' else None
gate=int(sys.argv[7]) if len(sys.argv)>7 and sys.argv[7]!='-' else None
import os;WU=os.environ.get('WU')=='1'
sc=io.read(scen);roster,index,costs,refs=io.load_sources(sc);cards,_,_=S.catalog()
def cost(lu):
    c=json.loads(json.dumps(costs))
    try:S.apply_hypothetical(lu,roster,c)
    except Exception:return 999
    return sum(c[g.split('+')[0]]['cost'] for g in lu)
best={}
for r in roster['cards']:
    c=r['observed_current_Card14'];row=cards.get(c['id'],{})
    if (str(row.get('Rare')) not in('3','4','5') or c['level']<60) and not (WU and str(row.get('shili'))=='2'):continue
    k=c['id'];key=(c['stars'],c['level'])
    if k not in best or key>best[k][0]:best[k]=(key,r['instance'],row.get('Name'))
inst={r['instance']:r for r in roster['cards']}
usedid={inst[g.split('+')[0]]['observed_current_Card14']['id'] for g in base}
def vv(lu):
    d={"lineup":lu,"lvl":60}
    if sid is not None:d["sid"]=sid
    if gate is not None:d["gate"]=gate
    return d
V={'基準':vv(base)}
for cid,(key,i,nm) in best.items():
    if cid in usedid:continue
    for slot in range(len(base)):
        lu=list(base);lu[slot]=i
        if cost(lu)<=166:V[f'{nm}{key[0]}★{key[1]}換{slot+1}']=vv(lu)
    if len(base)<8:
        for slot in range(len(base)+1):
            lu=list(base);lu.insert(slot,i)
            if cost(lu)<=166:V[f'{nm}{key[0]}★{key[1]}插{slot+1}']=vv(lu)
json.dump({"out":"unused","seeds":list(range(a,b)),"control":"基準","scenario":scen,"variants":V},open(out,'w',encoding='utf-8'),ensure_ascii=False)
print(len(best),len(V),len(V)*(b-a))
