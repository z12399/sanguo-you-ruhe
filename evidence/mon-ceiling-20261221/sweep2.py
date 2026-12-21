import json,sys,os,xml.etree.ElementTree as ET
os.environ.setdefault('SANGUO_CEILING_COST_CAP','999')
sys.path.insert(0,'tools/phone-native'); sys.path.insert(0,'src')
import export_cases_rune  # noqa
from sanguo._guild_boss import search as S
sc,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
C=S.ROOT/S.CONFIG
g=[int(e.get('id')) for e in ET.parse(C/'CardGuide.xml').getroot().iter('Card')]
cards={int(c.get('ID')):c for c in ET.parse(C/'CardBaseInfo.xml').getroot().iter('Card') if (c.get('ID') or '').isdigit()}
rares={int(e.get('id')):int(e.get('rare')) for e in ET.parse(C/'Inscription.xml').getroot().iter('Inscription') if e.get('rare')}
iname={int(s.get('ID')):s.get('Name') for s in ET.parse(C/'CardSkill.xml').getroot().iter('Skill') if (s.get('ID') or '').isdigit()}
SKIP={'烤羊','月饼','草包','苍雪'}
pool=[];seen=set()
for i in g:
    c=cards.get(i)
    if c is None or c.get('Rare') not in('4','5') or c.get('Name') in SKIP or i in seen:continue
    seen.add(i);pool.append(i)
M=['new164~90+2278#6705','new141~90+2278#6705','new178~90+2292#6756','new174~90+2294#6756','new181~90+2294#6756']
names={cards[int(x.split('~')[0][3:])].get('Name') for x in M}
scen=f"models/boss-rotation-special{sc}-scenario-20261102-v2.json"
V={'M':{"lineup":M,"sid":5,"lvl":60,"gate":4}}
def add(k,l,sid=5):
    try:S.compose_case(scen,l,1,8)
    except Exception:return
    V[k]={"lineup":l,"sid":sid,"lvl":60,"gate":4}
for i in pool:
    nm=cards[i].get('Name')
    if nm in names:continue
    for slot,tag in [(2,'張寧格'),(3,'伏皇后格'),(4,'關興格')]:
        l=M[:];l[slot]=f'new{i}~90+2294#6756';add(f'{tag}|{nm}#{i}',l)
for ins,r in rares.items():
    if r<6 or ins in(2278,):continue
    for slot,tag,base in [(0,'卑彌呼銘文','new164~90'),(1,'魔關羽銘文','new141~90')]:
        l=M[:];l[slot]=f'{base}+{ins}#6705';add(f'{tag}|{iname.get(ins,ins)}',l)
for sid,nm in [(1,'雷暴'),(2,'援兵'),(3,'石膚'),(7,'爆破'),(8,'復生'),(11,'淨化')]:
    add(f'兵法|{nm}',M,sid)
json.dump({"scenario":scen,"seeds":list(range(a,b)),"workers":3,"control":'M',"variants":V},open(out,'w',encoding='utf-8'),ensure_ascii=False)
print(len(V))
