# 金券怎麼花｜12/20 新制，2026-12-21 覆核

> **12/21 實機更新**　[49 金券自選、六階銘文、當期卡包與實際缺魂比較](gold-live-20261221.md)。本期節日已確認高級卡可自選，銘文可用金銀券兌換。下文保留先前條件試算，缺口與商品以實機更新為準。

**先看差幾魂。兩人各差 1 魂時地牢一箱就有用，各差 4 魂以上時，三箱也無法當期補完。** 接續[前次目標、單價及實機紀錄](phantom-vault-super-pack-20261205.md)和前次對話，只讀既有資料，未操作帳號。平台為 Google Android 國際版，快取日期依倉庫路徑，小版本未載者未知。

## 預算和持卡

- **使用者提供**：12/20 新制 200 元 7 券，累計 500 元共 18 券。每券分攤 28.57、27.78 元，追加 300 元的 11 券平均 27.27 元。相對舊 6、15 券，單價下降 14.29%、16.67%，500 元券量多 20%。5 券約分攤 142.86 或 138.89 元，不是現金售價。未推算更高檔。
- **已確認的歷史狀態**：[12/18 快照](../evidence/roster-20261218/cards.json)共 338 張。龐德 1★ Lv80 幻化!、辛憲英 3★ Lv70 自癒5、王平 4★ Lv70 補刀，各一張。距 5★ 差 4、2、1 星，不能直接換成缺卡張數。12/19 使用者最想補龐德、辛憲英，王平差最後一次。
- **決策假設**：雙主目標中能立即升星者先。條件相同先辛憲英（較近 5★），再龐德。若以最快完成一張為目標，王平可先，補完移出。未證明單星增傷。散魂、升星材料、餘券和當期 VIP 未知。前文記 VIP1，不能假設已達 V8。

## 商店和節慶

12/05 Google 0.43.3.23 兌換商店見于吉、董白、甄姬各 5 金禮券，庫存各 1/1。前次對話另見于吉、董白 5，甄姬價格被遮，只能引用舊價。12/18 于吉 5／3／1★、董白 5／1★、甄姬 5★，三人均已有五星。除非要第二張上陣，先跳過。于吉另有重生5 的 3★ 及 1★ 備卡。

[12/01 公告](../evidence/client-resources/runtime-cache-google-20261201/assets/config/Billboard2.xml)分列節日、金券包活動。[TapTap 0.43.3 文字](../evidence/client-resources/taptap-0.43.3/assets/fonts/TextStrings.xml)列 FESTIVAL_MONEY0 金禮券、節日兌換和地牢金券提示。卡包貨幣碼為 3，欄位不同，尚不能證實共用餘額。節慶與商店是否同庫存、本期售價、券效期均未知。同品同庫存只計一次，分錢包就分開算。

**使用者提供（2026-12-21，本次對話）**　指定整卡只賣甄姬、董白、于吉這一級的牌。沿用國際 Google Android 情境，當期版號及完整名單未知。三人是舉例。龐德、辛憲英、王平不列入這個直售管道的預算，取消每張預留 5 券的舊假設。其他活動自選箱另看實際名單及價格。

## 12/21 深入覆核｜這輪能不能補完

先分清「拿到任一魂」「湊足同一人的缺口」「每券長期進度」。兩個人各拿一魂，不能合併成同一人的兩魂。星級也查不出目前已有幾魂。以下以辛憲英、龐德為雙目標，用使用者提供的整卡 30 魂當量，假設整卡可滿足一次缺口、材料足夠。補完指取得足額素材，未驗證實際升星。普通包沿用下文歷史獨立抽樣情境。地牢只計本輪實際新增的 3008，尚未取得時不要預算為必得。

| 兩人各自還差 | 一箱 | 兩箱 | 三箱 | 普通一包 | 一包加三箱 |
|---|---:|---:|---:|---:|---:|
| 1 魂 | 33.33% | 55.56% | 70.37% | 13.58% | 74.40% |
| 2 魂 | 0 | 5.56% | 14.81% | 13.58% | 26.39% |
| 3 魂 | 0 | 0 | 0.93% | 13.58% | 14.38% |
| 4–30 魂 | 0 | 0 | 0 | 13.58% | 13.58% |

表內為至少補完一人，成本不同。若辛差 1、龐差 2，三箱為 48.15%。若只看辛且差 1，三箱為 42.13%。手算核對兩人各差 2 的兩箱必須同人連中，機率 2 × (1/6)²。三箱有恰中兩次及三次兩種，合計 2 × (3 × 5 + 1) / 216。

**先後順序有價值。** 假定 18 券、願意追獎勵、確定 1 券能拿三箱、只求補完任一人就停，且等開箱後仍能抽包。兩人各差 1 時先地牢，失敗再抽。成功率同為 74.40%，平均花 1＋10 × (1−70.37%) ≈ 3.96 券。先抽再視結果進地牢平均花 10.86 券。若只願意多花一券，三箱後停手也有 70.37%，補抽十連只再增約 4.02 個百分點。各差 4 以上只求當期補完就可略過地牢。只打到 50 或不願承擔抽空風險時不執行這套方案。

**還沒打過時怎麼判斷。** 設 p60、p80、p100 為從付款點出發的累積到達機率，依序不增。兩人各差 2 時，本輪地牢補完率為 (p80−p100) × 5.56% ＋ p100 × 14.81%。即使穩到 80，也要約 86.7% 機會到 100 才追平一包的單次補完率。若只會全拿或全空，門檻約 91.7%。這兩個門檻只比單次成功率。實戰只見 [12/12 卡關](dungeon-live-20261212.md)及[到 50 前的模擬](dungeon-eval-20261214.md)，不能外推成實際 p100。

**只求累積就改用每券效率。** 若所有魂都有用，普通包每券約 0.435 雙目標魂，一券地牢需平均新增超過 1.304 箱。穩到 60、不算 100 時，只要過 80 機會高於 30.43% 就勝出。若要兩券，需超過 2.609 箱。若只發最高檔，最多一箱，純目標魂就落後。其他四人朱然、程昱、孟達、張溫在 12/18 持卡快照均未見，不能把他們的散魂直接當作新卡，也不能據此判定圖鑑未開。

同樣 10 券，假設未來有十輪各付一券、每輪都能重新領兩箱，合計 20 箱。兩人各差 6 時補完任一為 19.99%，各差 7 時只剩 7.41%，跨過普通一包的 13.58%。這是時間成本與可重領條件的敏感度測試，同一輪重開不套用。

## 追查其他整卡來源

2026-12-21 解析 Google Android [10/31 箱表](../evidence/client-resources/runtime-cache-google-20261031/assets/config/RandomBox.xml)、[12/01 箱表](../evidence/client-resources/runtime-cache-google-20261201/assets/config/RandomBox.xml)及 [10/31 獎勵入口](../evidence/client-resources/runtime-cache-google-20261031/assets/config/SpecialReward.xml)。僅比較含三目標的有效 Card 與 CardPiece 節點，排除 XML 註解。比率按配置權重，未驗實服。以下均不列為現售指定卡。

| 整卡箱 | 雙目標占比 | 已知入口或限制 |
|---|---:|---|
| 2009 | 2/2 | 只列雙目標，取得方式未知 |
| 2012 | 2/4 | 儲值設定 type 4 的組 3、4 皆有 5000 元寶檔，其他檔不同 |
| 2015 | 2/3 | 只有辛憲英符合，另為諸葛果 |
| 2101 | 2/6 | 組 1 的 1000、2000 元寶儲值檔，含王平則 3/6。朱然列被註解 |
| 2104 | 2/6 | 12/01 新見，與 3008 同六人但給整卡。王平列被註解。超稀有 500 檔註解無法確定貨幣 |
| 4050 | 2/9 | 含王平則 3/9。兌換商店註解不足以證明可用金券買 |

另有單魂箱 2016、3005、3008、3100，只有 3005 含王平。未知當期活動是否開放、能否疊領或用金券換。若日後確認 2104 可單獨用券換，雙目標期望張數 1/3 除以普通每券 0.014493，約 23 券打平。以 20 券為例，一箱中任一 33.33%，兩包普通約 25.32%，普通仍有多中可能。已隨其他活動取得的箱先開再重算，別把額外儲值當作免費。

**保底敏感度。** 普通若僅九格有機會，雙目標約 12.31%，每券箱數門檻降至 1.174。超級若前九格照表，第十格在前九格落空後要有約 30.69% 命中雙目標，才追平普通三包十格基準。普通三包兩人都拿到僅 3.74%，35.47% 是至少一人。整包重抽或保底機制不同時需重算。

## 按餘額執行

以下假設券可留存、同錢包。地牢只打到 50 關時支出為零。若改追里程碑且符合下節條件，最多續行一次。普通包只在確認當期仍含目標、願意承擔落空風險時考慮。

| 餘額 | 先留券 | 只續行一次 | 若選普通十連 |
|---|---|---|---|
| 7（200 元） | 留 7 | 留 6 | 不足 10 券 |
| 18（累計 500 元） | 留 18 | 留 17 | 一包剩 8，另續行一次剩 7 |
| 30 | 留 30 | 留 29 | 每包後重算，若留門票最多兩包 |

若確認即將失效，先看能立即補缺的商品，再看能跨檔的地牢，最後才考慮普通包。

## 地牢續行與重開

[12/12 實戰](dungeon-live-20261212.md)及[12/14–15 更新](dungeon-eval-20261214.md)顯示，敗後免費重置保進度重打，刷新換敵，起始各 10 次，重置按輪恢復。曾卡在 34，不能把到 60 當必然。[10/31 設定](../evidence/client-resources/runtime-cache-google-20261031/assets/config/CommonConfig.xml)列 RogMoneyLevel=50、RogEventMoney=1、RogRestartMoney=1、RogMaxRestart=3。免費 MaxReset=10 另計。[舊 iOS 0.39.0](dungeon.md)記每日一次且保留最高紀錄，不能把 3 當本版每日三次。重開後是否重收、續行涵蓋範圍及重複領獎未知。

**補查 80 點**：[RogInfo](../evidence/client-resources/runtime-cache-google-20261031/assets/config/RogInfo.xml)採 pts，前次對話見 60、100 關寶箱兩人各 16.67%，80 點亦列 3008，未見當期畫面。[10/31](../evidence/client-resources/runtime-cache-google-20261031/assets/config/RandomBox.xml)和[12/01](../evidence/client-resources/runtime-cache-google-20261201/assets/config/RandomBox.xml)兩份 3008 都是辛憲英、龐德、朱然、程昱、孟達、張溫，各權重 1、每次 1 魂，無王平。名稱按[卡表](../evidence/client-resources/runtime-cache-google-20261031/assets/config/CardBaseInfo.xml)對 ID。

| 點數 | 該檔新增 | 累計雙主目標期望魂 | 至少一次中任一主目標 |
|---|---|---:|---:|
| 60 | 3008 ×1、Money 100、六型丹 1 | 0.333 | 33.33% |
| 80 | 3008 ×1、Money 200、六型丹 2 | 0.667 | 55.56% |
| 100 | 3008 ×1、Money 300、六型丹 3 | 1.000 | 70.37% |

假設一券涵蓋全段、點數對應關數、逐檔累領且各箱獨立等權。n 箱至少一次為 1−(2/3)ⁿ。三箱單指一人平均 0.5 魂，至少中一次 42.13%，兩人都中僅 13.89%。若只發最高檔則僅一箱。更正舊版箱號。150、200、250 點及排名前 15 列 3007，300、350、400 點列 3009。兩箱均不含三目標。

**停手**：沿用只到 50 的目標就花零券。若改追獎勵，先免費到門檻，確認 1 券涵蓋下一檔、有把握過才續行。由 50 往後各檔到達率為 p60、p80、p100，預期雙目標魂為 (p60+p80+p100)/3，最多 1。另看 Money 合計 600、六型丹 6 或排名提升。第二次扣券、只剩已領檔或換隊仍無望即停。付費重開預設 0，除非可提高未領檔或排名收益。重開 1 再續行 1 若只多一箱，平均每券只有 1/6 雙目標魂。

## 金券十連與超級抽

[11/01 保存的卡包](../evidence/live-cardshop-offers-20261101.json) offers 3、4 分屬 10/23、10/30 起的活動。普通底價 10、VIP0，display_rows 空白。超級底價及顯示價 30、VIP8。皆寫十張 A–S、至少一張高級卡、附五魂。公告曾列超級包調整，以下僅為歷史池試算。

每包 143 個整卡列，取 cards 的 raw_value_f32 除以 100。普通龐德、辛憲英、王平各 0.724638%；超級前兩人各 0.394737%，王平 0.789474%。card_souls 各 22、23 列，均未列 157、156、79。超級贈魂合計僅 95.8333%，缺額不分配，不計三人的贈魂收益。若獨立同分布，至少一次為 1−(1−組內單抽率總和)ⁿ，期望張數為 n 乘該總和。保底改抽未知，非官方實抽率。

| 方案 | 龐德或辛憲英單指一人 | 王平 | 雙主目標任一 | 三人任一 | 三人期望整卡 |
|---|---:|---:|---:|---:|---:|
| 普通 10 券 | 7.01% | 7.01% | 13.58% | 19.73% | 0.2174 |
| 普通三包 30 券 | 19.60% | 19.60% | 35.47% | 48.28% | 0.6522 |
| 超級一包 30 券 | 3.88% | 7.62% | 7.62% | 14.71% | 0.1579 |

雙主目標每券期望魂當量，普通 0.435，超級 0.079。地牢只多一箱至多 0.333，三檔到達率合計超過 1.30435 時，一券地牢才勝普通包的平均魂效率。單魂不能替代整卡。只補王平時 3008 為零，普通仍比同額超級有利。改追普通整卡池外的呂綺玲、黃舞蝶再重算超級包。

## 其他用途與待核對項

12/20 Google 0.43.3.25 幻境寶庫 ×6 為法正、程昱。寶庫與 12/05 的 V6 超級十連（2,888 元寶）均用元寶，不能套用其贈魂、保底或累抽進度。銘文、丹藥、造型未確認當期可用金券買。依[規則](rules.md)，魔王規劃五階以下銘文取得成本按零，只有六階確切缺口或能立即解鎖升星的材料才另估，造型不預留。

下次以同版本畫面核對商品限購、券圖示與期限、散魂缺口、50 後收費和 80 點累領文字、當期兩包預覽及保底即可。無須為驗證而消費、刷新或重置。

## 重算與檢查

從倉庫根目錄以 Python 3.12 執行下段，僅讀取已追蹤資料。chance(1,3,gap_b=2) 表示辛缺一、龐缺二，開三箱。動態規劃逐次累計互斥結果，檢查總機率及手算案例。

```python
from pathlib import Path
from collections import Counter
from math import isclose
import json
import xml.etree.ElementTree as ET

def read(name):
    return json.loads(Path('evidence', name).read_text(encoding='utf8'))

def xml(name, date='20261031'):
    return ET.parse(f'evidence/client-resources/runtime-cache-google-{date}/assets/config/{name}.xml')

A, B, W = 156, 157, 79
names = {int(x.get('ID')): x.get('Name') for x in xml('CardBaseInfo').iter('Card')}
owned = [x['card'] for x in read('roster-20261218/cards.json')['cards']]
for i in [A,B,W,163,166,171,173]:
    print(names[i], [x['stars'] for x in owned if x['id']==i])
offers = read('live-cardshop-offers-20261101.json')['offers']
for i, cost in [(3,10),(4,30)]:
    o = offers[i]
    p = {x['card_id']:x['raw_value_f32']/100 for x in o['cards']}
    assert o['base_price']==cost and len(p)==len(o['cards'])==143
    assert isclose(sum(p.values()),1,abs_tol=1e-5)
    assert not {A,B,W}.intersection(x['card_id'] for x in o['card_souls'])
    assert p[A]==p[B]
    if i==3:
        normal=p[A]+p[B]
    for n in ([10,30] if i==3 else [10]):
        print(i,n,'雙、三、雙皆有、雙魂/券',1-(1-2*p[A])**n,
              1-(1-2*p[A]-p[W])**n,1-2*(1-p[A])**n+(1-2*p[A])**n,
              30*2*p[A]*10/cost)
    if i==4:
        print('超級第十格打平普通三包',1-(1-normal)**30/(1-2*p[A])**9)

def boxes(date):
    result={}
    for x in xml('RandomBox',date).iter('RandomBoxs'):
        rows=Counter()
        for b in x:
            for c in b:
                if c.tag in ('Card','CardPiece'):
                    rows[c.tag,int(c.get('id')),int(c.get('value','1'))]+=int(b.get('rate'))
        if any(k[1] in (A,B,W) for k in rows) or x.get('type') in ('3007','3009'):
            assert all(len(b)==1 and b[0].tag in ('Card','CardPiece') for b in x)
            result[x.get('type')]=rows
    return result

pool=boxes('20261031')
later=boxes('20261201')
assert later.keys()-pool.keys()=={'2104'} and all(later[k]==v for k,v in pool.items())
assert later['2104']==Counter({('Card',i,1):1 for i in (A,B,163,166,171,173)})
pool=later
for k,rows in pool.items():
    print(k,sum(rows.values()),[(t,i,v,r) for (t,i,v),r in rows.items() if i in (A,B,W)])
for group in xml('SpecialReward').getroot():
    for row in group:
        for x in row.findall('RandomBox'):
            if x.get('type') in pool:
                print(group.attrib,row.get('require'),x.attrib)
rog=xml('RogInfo')
print([(x.get('pts'),b.attrib) for x in rog.iter('PtsReward') for b in x.findall('RandomBox')])
assert pool['3008']==Counter({('CardPiece',i,1):1 for i in (A,B,163,166,171,173)})
assert [int(x.get('pts')) for x in rog.iter('PtsReward')
        if x.find("RandomBox[@type='3008'][@count='1']") is not None]==[60,80,100]

# 狀態為兩人的新增魂數，超過缺口就截斷。每個事件只會命中其中一人。
def chance(gap, boxes, packs=0, gap_b=None):
    gap_b=gap if gap_b is None else gap_b
    states={(0,0):1.0}
    for prob,qty in [(1/6,1)]*boxes+[(normal/2,30)]*(10*packs):
        nxt=Counter()
        for (a,b),mass in states.items():
            nxt[a,b]+=mass*(1-2*prob)
            nxt[min(gap,a+qty),b]+=mass*prob
            nxt[a,min(gap_b,b+qty)]+=mass*prob
        states=nxt
    assert isclose(sum(states.values()),1)
    return sum(v for k,v in states.items() if k[0]==gap or k[1]==gap_b)

assert isclose(chance(1,3),19/27)
assert isclose(chance(2,2),2/36)
assert chance(4,3)==0
assert isclose(chance(30,0,1),1-(1-normal)**10)
for n in (1,2,3,10,20,30):
    print(n,[round(chance(g,n)*100,4) for g in (1,2,3,4,5,6,7,8,9,10,30)])
for g in (1,2,3,4):
    print('一包加三箱',g,chance(g,3,1))
print('每券箱數門檻',3*30*normal,'九格情境',3*30*normal*.9)

print('辛差一、龐差二',chance(1,3,gap_b=2))
print('2104 等期望券數',1/3/normal)
print('三箱優於一包所需機率',chance(2,0,1)/chance(2,3))
```
