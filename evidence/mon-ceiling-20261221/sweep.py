import json,sys,os,xml.etree.ElementTree as ET
os.environ.setdefault('SANGUO_CEILING_COST_CAP','999')
sys.path.insert(0,'tools/phone-native'); sys.path.insert(0,'src')
import export_cases_rune  # noqa: patches hypothetical with runes
from sanguo._guild_boss import search as S
sc,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
C=S.ROOT/S.CONFIG
g=[int(e.get('id')) for e in ET.parse(C/'CardGuide.xml').getroot().iter('Card')]
cards={int(c.get('ID')):c for c in ET.parse(C/'CardBaseInfo.xml').getroot().iter('Card') if (c.get('ID') or '').isdigit()}
SKIP={'烤羊','月饼','草包','苍雪'}
pool=[];seen=set()
for i in g:
    c=cards.get(i)
    if c is None or c.get('Rare') not in('4','5') or c.get('Name') in SKIP or i in seen:continue
    seen.add(i);pool.append(i)
B=['new164~90+2278#6705','new155~90+2278#6705','new178~90+2292#6756','new174~90+2294#6756','new181~90+2294#6756']
names={cards[int(x.split('~')[0][3:])].get('Name') for x in B}
scen=f"models/boss-rotation-special{sc}-scenario-20261102-v2.json"
V={'B 基準':{"lineup":B,"sid":5,"lvl":60,"gate":4}}
bad=0
for i in pool:
    nm=cards[i].get('Name')
    if nm in names:continue
    for slot,kit,tag in [(0,'+2278#6705','0號位'),(1,'+2278#6705','1號位'),(4,'+2294#6756','第5張')]:
        l=B[:];l[slot]=f'new{i}~90'+kit
        try:S.compose_case(scen,l,1,8)
        except Exception as e:bad+=1;continue
        V[f'{tag}|{nm}#{i}']={"lineup":l,"sid":5,"lvl":60,"gate":4}
json.dump({"scenario":scen,"seeds":list(range(a,b)),"workers":3,"control":'B 基準',"variants":V},open(out,'w',encoding='utf-8'),ensure_ascii=False)
print(len(pool),len(V),'bad',bad)
