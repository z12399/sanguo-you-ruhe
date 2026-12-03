"""全卡掃描：第 0 格主攻手換成圖鑑裡每張四、五星卡（排除節慶道具卡），其他四格維持第三版。"""
import json,sys,xml.etree.ElementTree as ET
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
g=[int(e.get('id')) for e in ET.parse(C+'CardGuide.xml').getroot().iter('Card')]
cards={int(c.get('ID')):c for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card') if (c.get('ID') or '').isdigit()}
SKIP={'烤羊','月饼','草包','苍雪'}
pool=[];seen=set()
for i in g:
    c=cards.get(i)
    if c is None or c.get('Rare') not in('4','5') or c.get('Name') in SKIP or i in seen:continue
    seen.add(i);pool.append(i)
support=["new178~90+2292#6756","new167~90+2294#6801","new174~90+2294#6756","new158~90+2294#6801"]
backs=["new13~90+2200","card67","new315~90+2200"]
kits={'狂刺豪氣符':'+2278#6756','得道豪氣符':'+2292#6756','豪氣灭吳':'+2200#6706'}
skip_ids={178,167,174,158}
V={}
for i in pool:
    if i in skip_ids:continue
    nm=cards[i].get('Name')
    b=backs if i not in (13,315) else ["new24~90+2200","card67","new11~90+2200"]
    for kn,k in kits.items():
        V[f'{nm}#{i}|{kn}']={"lineup":[f'new{i}~90'+k]+support+b,"sid":5,"lvl":60,"gate":4}
V['關興#181|基準 狂刺灭吳']={"lineup":["new181~90+2278#6706"]+support+backs,"sid":5,"lvl":60,"gate":4}
seeds=list(range(int(sys.argv[2]),int(sys.argv[3])))
json.dump({"out":"unused","seeds":seeds,"control":'關興#181|基準 狂刺灭吳',"scenario":"models/boss-rotation-special1003-scenario-20261102-v2.json","variants":V},
  open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
print(len(pool),len(V),len(V)*len(seeds))
