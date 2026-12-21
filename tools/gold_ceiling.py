"""用歷史金券卡池重算自選上限。於專案根目錄執行，不會變更檔案。"""
from pathlib import Path
from math import isclose
import json
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1] / 'evidence'
config = root / 'client-resources/runtime-cache-google-20261031/assets/config'
offers = json.loads((root/'live-cardshop-offers-20261101.json').read_text(encoding='utf8'))['offers']
names = {int(x.get('ID')):x.get('Name') for x in ET.parse(config/'CardBaseInfo.xml').iter('Card')}
chests = ET.parse(config/'ChestBox.xml')
cap = {}
for box,price,count in [(16,49,16),(15,99,23),(18,299,5)]:
    group = chests.find(f".//ChestBoxs[@type='{box}']")
    assert len(group)==count
    for card in group:
        i=int(card.get('id'))
        assert card.tag=='Card' and card.get('star')=='1' and i not in cap
        cap[i]=price
assert len(cap)==44

def pool(index):
    p={x['card_id']:x['raw_value_f32']/100 for x in offers[index]['cards']}
    assert isclose(sum(p.values()),1,abs_tol=1e-5)
    return {i:p.get(i,0) for i in cap}

def hit(p, draws=10):
    return 1-(1-p)**draws

def report():
    for index in (3,4):
        p=pool(index)
        cost=offers[index]['base_price']
        assert cost=={3:10,4:30}[index]
        print('每包券數',cost)
        for i,value in cap.items():
            q=hit(p[i])
            if q:
                assert cost/q>value
            print(names[i],value,round(q*100,3),round(cost/q,1) if q else '-')
        for group in [[156,157],[156,157,79,80,166],[156,157,79,80,166,155,25],[155,25],[77,315,178,180,186]]:
            # 每張只要一次，餘下重複整卡、贈魂與非目標收益不計。
            print(group,'至少一人',hit(sum(p[i] for i in group)),
                  '首包期望省下的自選券',sum(cap[i]*hit(p[i]) for i in group))
    print('地牢先湊龐德或程昱')
    for target in (12,11,24):
        for k in (1,2,3):
            # 還差 d 魂，按每輪獨立等權 k 箱、每輪一券計算，達標即停。
            e=[0.]
            for d in range(1,target+1):
                from math import comb
                prob=[comb(k,r)*(1/6)**r*(5/6)**(k-r) for r in range(k+1)]
                e.append((1+sum(prob[r]*e[max(0,d-r)] for r in range(1,k+1)))/(1-prob[0]))
            assert 6*target/k-1e-8 <= e[-1] < 6*target/k+1
            print(target,k,round(e[-1],3))
    assert isclose(hit(.1,2),.19)

if __name__=='__main__':
    report()
