# 原韓當跨過下一個傷害窗口：P43持有來源附錄

這是固定338快照與已凍結P43來源地圖的**純來源篩選**，沒有組新陣容、造Card14、改gear、跑native／測試或開HP轉攻epoch。它不排序王傷、不推薦配隊，也不阻擋兩卡doc收尾。

在42個實際持有P43 SkillID／61實例中，只選「p3=1增加current／maxHP，p5不是self」：得到**9個SkillID、11實例、7個CardID**。全部是flat量、field抽樣；目前沒有持有的highestAT定向HP技能，也沒有按施者HPBase比例給別人的持有分支。完整有序出生skills與原10欄技能資料保存在`owned-HP-support001.public.json`，自增HP的19個SkillID另列排除：15個flat固定量、4個比例型（391／1239／1241／1268），均不能拿來補韓當。

下表是幾種可辨識機制的完整來源清單，**不按效果強度排序**。gear欄依序為來源中的`bless／inscription／rune／skin`，沒有更換、補0或新建欄位。

|持有實例／CardID|P43 SkillID|來源量／選取數|來源施放型態及Condition|原XML Pre|原gear|
|---|---:|---|---|---:|---|
|黃忠card4／15|1680|flat2500／5|Summon=1；`a11,a12,a13,a14`|1|407／2184／0／0|
|祝融card73／47|1600|flat500／5|ordinary；`a31`|3|304／2154／0／0|
|王雙card80／137|1474|flat250／2|ordinary；空Condition|3|9／2130／0／0|
|賈詡card104／49|1631|flat1400／5|Summon=1；空Condition|2|116／2053／0／0|
|賈詡card183／49|1631|flat1400／5|Summon=1；空Condition|2|90／2187／0／0|
|魯肅card152／45|1428|flat400／5|ordinary；空Condition|1|120／2263／0／0|
|魯肅card262／45|1428|flat400／5|ordinary；空Condition|1|418／2221／0／0|
|于吉card207／69|2364|flat600／1|ordinary；空Condition|2|91／2164／0／0|
|于吉card227／69|2368|flat1400／2|ordinary；空Condition|2|172／2093／0／0|
|于吉card256／69|2365|flat800／1|ordinary；空Condition|2|0／0／0／0|
|諸葛果card260／155|3394|flat200／5|ordinary；空Condition|3|134／2054／0／0|

**Pre是原XML來源，不是這11個實例的新原生出生wait讀回。** 338沿用的出生收據沒有wait欄，機讀版`native_original_birth_wait=null`，沒有由目前remaining_wait倒推。Pre也不能單獨換成首次上場或施法UI回合；原全部gear、降臨／ordinary路徑、場位容量、其他技能與RNG都要保留。

## 什麼情況下能選到韓當

這9項全部走同Player的`chooseCardsInField(n,NULL)`，韓當必須在當次選目標時仍是state2的己方field實例。NULL排除引數沒有排除韓當，也沒有指定優先補他；caster本身也可能被選。場上符合數不多於n的快路與有更多候選時的原RNG抽選要分開，所以于吉選1／2、王雙選2在加入其他卡後不保證命中韓當。

魯肅1428與諸葛果3394可辨識普通階段、無額外Condition的群體flat增長；賈詡1631可辨識入場一次的flat1400；于吉／王雙可辨識小選取數；祝融與黃忠保留原Condition依賴。這只是**機制形態的代表**，不是最佳候選排名。黃忠逗號條件不在此稿改成猜測的OR／AND，也不能只憑`Pre=1`保證早補。

原P43正`hpMaxChange`會同時加current和maxHP，不是`receiveHeal`，不因滿血就全溢補。但普通施者的magic gate、Summon排程、原HP／AT光環與其他writer仍會改變場景；也不能只把某項P43抽出，丟掉完整卡與gear的其他效果。

## 這個窗口需要什麼，不能承諾什麼

兩卡已見韓當反彈後剩264，下一筆魔法分派請求1250。在**所有其他writer、AT、來襲數值、命中、選取、時序均不變，且這份currentHP增加確實先落到原韓當**的單一反事實算式中，`264+g−1250>0`要求整數g至少987。這不是自然對局預測，不表示任一面板增量≥987的卡都能救他。

原王7025會按目標maxHP取50%作傷害請求，增加maxHP也可能增加其後這筆成本；不能把p1全當淨生存。新增卡還會變動韓當當前AT與反彈量、其他技能、場位對位、孫權資格及tape消耗。入場加成太早或太晚、韓當先死、抽不到韓當、施者被封、reset還原maxHP，都可能讓來源量沒有變成需要的生存窗。

下一個輸入若要使用其中一種形態，先固定「何時、哪個原技能、選到哪個原韓當、current／maxHP各變多少」，再固定他是否跨過反彈→魔傷→王複攻窗口。此稿沒有執行、沒有推薦新陣容，沒有查所有heal族，也沒有保證40回合或重新開始自耗HP轉攻線。

## 002版本說明

本版僅修正上述自身HP排除計數；可支援別人的11實例／7CardID／9SkillID與原56168B機讀資料不變。原README、handoff001及資料保留原bytes；未重跑整包、測試或native，沒有選定下一個實驗或改裝備。
