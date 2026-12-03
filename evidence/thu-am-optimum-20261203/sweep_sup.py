"""全卡掃描輔助位：主攻手魔*關羽（狂刺＋灭吳），四格輔助各換成圖鑑每張四、五星卡（激勵＋豪氣符）。"""
import json,sys,xml.etree.ElementTree as ET
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
g=[int(e.get('id')) for e in ET.parse(C+'CardGuide.xml').getroot().iter('Card')]
cards={int(c.get('ID')):c for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card') if (c.get('ID') or '').isdigit()}
SKIP={'烤羊','月饼','草包','苍雪'}
pool=[];seen=set()
for i in g:
    c=cards.get(i)
    if c is None or c.get('Rare')!='4' or c.get('Name') in SKIP or i in seen:continue
    seen.add(i);pool.append(i)
CARRY="new141~90+2278#6706"
SUP=[("寧",178,"new178~90+2292#6756"),("戲",167,"new167~90+2294#6801"),("伏",174,"new174~90+2294#6756"),("仲",158,"new158~90+2294#6801")]
BK=["new13~90+2200","card67","new315~90+2200"]
V={'基準 魔關羽第四版':{"lineup":[CARRY]+[s[2] for s in SUP]+BK,"sid":5,"lvl":60,"gate":4}}
used={141,178,167,174,158,13,110,315}
for k,(nm,cid,gene) in enumerate(SUP):
    for i in pool:
        if i in used:continue
        lu=[CARRY]+[s[2] for s in SUP]+BK
        lu[1+k]=f'new{i}~90+2294#6756'
        V[f'{nm}→{cards[i].get("Name")}#{i}']={"lineup":lu,"sid":5,"lvl":60,"gate":4}
seeds=list(range(int(sys.argv[2]),int(sys.argv[3])))
json.dump({"out":"unused","seeds":seeds,"control":'基準 魔關羽第四版',"scenario":"models/boss-rotation-special1003-scenario-20261102-v2.json","variants":V},
  open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
print(len(pool),len(V),len(V)*len(seeds))
