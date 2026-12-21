"""2026-12-21 Google 0.43.3.25。從專案根目錄執行。只使用本地證據。"""
import json
import math
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parents[1] / 'evidence'
def xml(date, name):
    return ET.parse(root / f'client-resources/runtime-cache-google-2026{date}/assets/config/{name}.xml')

# 12/21 逐頁核對，順序為辛、龐、王、法、程
ids = [156, 157, 79, 80, 166]
short = [30 - x for x in [6, 18, 24, 25, 19]]
chest = xml('1031', 'ChestBox').find(".//ChestBoxs[@type='16']")
assert len(chest) == 16 and all(x.tag == 'Card' and x.get('star') == '1' for x in chest)
assert [int(x.get('id')) for x in chest] == [35,64,65,69,70,75,79,80,153,154,156,157,163,166,171,173]
box = xml('1201','RandomBox').find(".//RandomBoxs[@type='3008']")
assert all(x.get('rate') == '1' and x[0].get('value') == '1' for x in box)
pool = [int(x[0].get('id')) for x in box]
assert sorted(pool) == [156,157,163,166,171,173]
offers = json.loads((root/'live-cardshop-offers-20261101.json').read_text(encoding='utf8'))['offers']

def pack(index, draws):
    p = {x['card_id']:x['raw_value_f32']/100 for x in offers[index]['cards']}
    assert math.isclose(sum(p.values()), 1, abs_tol=1e-5)
    if index == 3:
        assert [round(p[i]*100, 2) for i in ids] == [.72,.72,.72,.72,.43]
        assert not set(ids).intersection(x['card_id'] for x in offers[index]['card_souls'])
    def hit(group):
        return 1-(1-sum(p[i] for i in group))**draws
    print(index, draws, '單辛、雙主、前四、五人、程、五人期望不同人數',
          *(round(v,6) for v in [hit(ids[:1]),hit(ids[:2]),hit(ids[:4]),hit(ids),
                                hit(ids[-1:]),sum(hit([i]) for i in ids)]))
    return [p[i] for i in ids]

def first_completion(indices, limit):
    # 已完成的狀態不再流入下一輪。每箱只會增加一人的散魂。
    gaps = [short[i] for i in indices]
    assert all(ids[i] in pool for i in indices)
    active = {(0,)*len(indices):1.}
    result = [0.]
    for n in range(1, limit+1):
        nxt = Counter()
        for key, mass in active.items():
            nxt[key] += mass*(6-len(indices))/6
            for i,g in enumerate(gaps):
                if key[i]+1 < g:
                    new = key[:i]+(key[i]+1,)+key[i+1:]
                    nxt[new] += mass/6
        active = nxt
        result.append(max(0.,1-math.fsum(active.values())))
    assert result[min(gaps)-1] < 1e-12
    assert math.isclose(result[min(gaps)], (1/6)**min(gaps),abs_tol=1e-13)
    return result

if __name__ == '__main__':
    for n in (9,10,30,36,40,50):
        p = pack(3,n)
    pack(4,10)
    for subset in ([0,1],[0,1,4]):
        f = first_completion(subset,96)
        print(subset, '箱數與至少合一張機率', [(n,round(f[n],8)) for n in (3,12,20,30,54,60,90)])
        print('首次過半箱數', next(n for n,x in enumerate(f) if x>=.5))
    print('雙主與五人每券整卡期望，自選相對普通的倍率',*[1/(49*sum(p[:j])) for j in (2,5)])
    print('六階任一命中，兩箱',[(k,round(1-(1-k/28)**2,5))for k in (1,3,5,7,9)])
