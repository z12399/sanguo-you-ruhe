# 軍團1100：賈詡補上一次複攻，韓當仍未走到再偷攻

固定韓當／孫權後加入原賈詡，**確實讓原韓當跨過先前致死的1250魔法分派，並讓王真正複攻一次；下一筆7025半maxHP傷害使韓當離場，沒有完成第二次偷攻**。這次把斷點從D1→C1前，推到C1→D2之間；仍不是永動、最佳隊或40回合生存。

實際完成時間為UTC2026-11-01 16:00:22，即台北**2026-11-02 00:00:22**。Google國際Android0.43.3／102、凍結原庫`31ee9c66…a1e4a`及固定runtime配置候選；唯一新輸入完成1 main＋1完整coldCP，各261個exec、終局UI10，兩份82,546-byte raw gzip逐byte相同。這是離線條件實驗，沒有登入、ADB、Computer Use、新實戰或既有裝備／真金改動。

## 固定輸入與證據身分

[三卡情境](../models/guild-boss1100-jiaxu-support-scenario-20261102-v1.json)依序為`card76`韓當／Card66、`card54`孫權／Card17、`card104`賈詡／Card49，成本43→64。原兩卡與新卡的完整Card14、原gear及全部17個出生技能保留，沒有刪技、改HP、換裝、重排或換tape救場。[預固定問題與分支預測](../models/guild-boss1100-jiaxu-support-prediction-20261101-v1.json)仍是原2026-11-01的歷史內容，不因正式alias或完成日期跨日而改寫。

原王585的七技、BP、覆寫`[0,500000000,500000000]`、256項tape、八個時鐘short、Auto及80內部turn上限沿用原兩卡條件。相同初始tape不表示新增整卡後的消耗與事件仍相同；新增卡也會改變場位與原技能作用。

|分類|本批含義|
|---|---|
|使用者提供|以持有卡研究魔王／軍團邪神的機制鏈及傷害；不等於這隊已獲實服驗收。|
|已確認|固定完整輸入下的原技能／API範圍、HP寫入、場面快照、終局與完整coldCP；以下逐項保留直接觀測和來源重建的差別。|
|待驗證假設|換卡、換時序或新增生命供應能否讓同一韓當完成D2；本批未執行其他候選。|
|未知|server輸入合法性、gross與積分公式、未hook中間getter／selector及所有技能完整族語義。|

賈詡原Lv60／5星／evolve4，保bless116、inscription2053、rune0、skin0，birth順序為1621／P302、1626／P10、1631／P43、2053／P61。1621及1616子技的重傷來源、1626亂武、普通攻擊與所有RNG副作用都在，不能把整卡結果當作單一P43收益。[P43來源手冊](native-prototype43-powerup-source.md)另解釋五參數、九形態、原始Condition／Summon與尚缺驗收。

## 原韓當的實際生命窗口

1631`[1400,0,1,5,1]`在UI5／step68以原Summon路徑作用三名original，各currentHP／maxHP加1400；韓當HPBase未被這個呼叫改動。它命中的是當時已在field的原卡，不是日後補發。韓當在孫權生命光環後為6550／6550，再由1631變成7950／7950。

下表逐筆對回原watch保存的九筆post-init HPstore及其API範圍，起始currentHP為4850，完整保留原裝備與孫權光環的前置增加；maxHP在1631之後的窗口為7950，HPBase為4850。maxHP採API前後及完整場面快照，沒有另加直接maxHPstore hook。死亡後負HP保留原寫入，不改成0，也不把overkill全部當可用生命扣除。

|UI／step|原技能／API與HPstore|currentHP變化|這筆能說明什麼|
|---|---|---|---|
|3／25|2046／`hpMaxChange`35，store36|4850→5150|原裝備的+300保留，不算賈詡收益。|
|5／65|孫權5／`hpMaxChange`80，store81|5150→6550|原生命光環+1400，與1631分開。|
|5／68|1631／`hpMaxChange`96，store97|6550→7950|current與max各+1400，HPBase不變。|
|6／123|7025／percent API176→BASE177，store178|7950→3975|50%請求3975，正可用HP回傳3975。|
|6／126|BASE185，store186|3975→2475|另筆請求1500；不憑相近時點補造未量到的最外caller。|
|7／142|2499反彈→BASE232，store233|2475→964|請求1511，反彈後原韓當仍活。|
|7／156|2053／`receiveHeal`298，store299|964→1600|請求636，HP實增636；實療由HP差確認。|
|7／165|魔法分派→BASE319，store320|1600→350|請求與正可用回傳1250，韓當仍是state2。|
|7／167|7025／percent API337→BASE338，store339|350→−3625|仍請求3975，正可用HP回傳只有350；其後dieCard340／grave349。|

同一原韓當的完整signed收支為`4850＋3736－12211＝−3625`；3736含三筆增上限寫入與636實療，12211含最後超殺寫入，不能把它直接報成可用HP傷害。兩筆7025的原百分比參數都是50、BASE請求皆3975，與maxHP7950吻合；正常observer未直接讀取其`+0x1c`override值，故不以這隊閉合P12所有分支。

1250的魔法分派路徑有原caller來源支持；最外Strategy1仍缺對應LR／SP真frame，只能按原兵法／commands與保存分派程式作來源相容歸因，不能把整條父子鏈寫成直接hook觀測。

2053原參數`[600,3,100,0,10000,8]`，p4=0走`600＋8%施者當時stored＋temporary總AT`，p5=10000不在此分支作cap。本次韓當那筆原請求是636，不能由「原面板算得636」單獨認證其實療；真正證據是同一`receiveHeal`範圍內964→1600的HP寫入。來源規格仍保留100%gate耗RNG、受傷state2 field抽三可含自身、全選亦耗抽樣RNG，以及逐recipient重讀施者AT。

全場原2053共6次exec、5筆recipient治療，請求合計3180，實際HP增加3158；韓當636、孫權636、賈詡1886。賈詡UI9那筆請求636，HP4386→5000只增加614，未轉成HP的22與容量限制相容；wound原值未直接tap，不能把22全部認證為純溢補，溢補／減療拆分仍未知。施者當時快照總AT455與原F32請求636相符，getter讀值本身未直接hook；raw W0也不當實療返回量。

## D1與C1成立，D2前換了一個致死窗口

UI7／step138，原韓當2971真正執行，對原王做負magic資格query後，兩筆`attackChange`把王storedAT1500→1350、韓當1361→1511，temporary皆0；D1第一段成立。

UI7／step166，原王7024在真正原exec範圍內呼API333 `attackChangeTo`，storedAT1350→1511，王temporary為0。入口場面中原韓當state2、卡內position0、總AT1511；孫權position1、賈詡position2，王position0。依原P64與穩定的前後快照，來源可唯一重建為原韓當的正對複攻；**findOpposite返回值未直接hook**，不能說是直接讀到selector結果。這個C1證據包含真原技能／API和原實例／位置，不只是兩個1511數字恰好相等。

step167隨即由王7025向同一韓當請求3975，350可用HP不足，韓當進墓地；其後沒有同一韓當的第二次合格2971。因此D1→C1已有實際見證，完整D1→C1→D2仍未成立。

P43的+1400確實改善前一個窗口，但maxHP也由6550變7950，使這段每筆半max請求由舊條件的3275變成3975。在**這個maxHP維持7950的實際窗口**，兩筆3975的signed請求合計7950，會吃完一次完整maxHP量；另有1500、反彈1511與1250分派，而韓當只在其間收到一筆636實療。這說明一次性生命增長與持續支出不同，不能外推所有增長技能、免疫或其他施放時點均無效。

## 王傷與原兩卡條件對照

|同一離線主線|原兩卡|加入原賈詡的三卡|
|---|---:|---:|
|成本|43|64|
|每次完整運行exec／終局UI|194／9|261／10|
|原王BASE已知候選小計|7520|9341|
|偷攻D1|成立，150|成立，150|
|王正複攻C1|未成立|成立一次|
|同一韓當再偷攻D2|未成立|未成立|
|第一個已見斷點|反彈後1250魔法分派|C1後7025半maxHP|

[小結果](../evidence/boss-support-jiaxu-20261101/summary.json)的三卡原王14筆BASE請求、正回傳與已知候選均合計9341；區間HP500000000→499990659的net恰相同，仍不能藉此升為certified gross。[曲線JSON](../evidence/boss-support-jiaxu-20261101/curve.json)與[CSV](../evidence/boss-support-jiaxu-20261101/curve.csv)顯示UI7／8／9／10累積為5732／8235／8788／9341。

相對原兩卡多1821是整卡條件對照，包含P302／P10／P61、普通攻擊、場位、時序與RNG變化，不是P43單技能邊際收益，也不是按成本或全持有卡搜尋的排名。[條件估分](../evidence/boss-support-jiaxu-20261101/conditional-score.json)只把已知小計代入明示的無加成100傷1分假說，逐call／整場取整為85–93；這是未校準假說投影，不是server分數區間，不套1101的2116訓練點或蜀／群3%加成。

## 保存與可重跑邊界

[假設](../evidence/boss-support-jiaxu-20261101/assumptions.json)、[原預註冊](../evidence/boss-support-jiaxu-20261101/preregistration.json)、[來源前審](../evidence/boss-support-jiaxu-20261101/source-readiness-review.json)、[觀測範圍](../evidence/boss-support-jiaxu-20261101/observer-coverage.json)、[作者實際判讀](../evidence/boss-support-jiaxu-20261101/actual-author-analysis.json)與[獨立實際審核](../evidence/boss-support-jiaxu-20261101/actual-independent-review.json)各自保存；完整raw／journal與所有版本、失敗稿的本機位置及hash見[保存索引](../evidence/boss-support-jiaxu-preservation-20261102.json)。作者／peer各自從凍結raw推導，本文不取代其獨立判定。

獨審分為輸入／完整CP／journal／王體曲線1,990項、生命週期與機制鏈1,094項、HP目標／真frame／store235項。主審先凍結自身結果，再讀作者小型JSON互核；HP子審先看過主審局部韓當鏈，明示非盲，另從整份raw重算，沒有讀作者處理稿。完整coldCP核對gzip、八個語義域、decoder streams與1,581行journal，沒有比較全部guest memory bytes。

每份fullview的`card-N`名稱會隨zone重新編號，不能當持久實例ID。作者初版timing001曾在韓當死後沿用錯誤名稱map；原稿保留、另立失效標記，timing002改以穩定observer guest actor／生命週期重建，原API／HP量化採穩定身分，未因這項分析標籤錯誤改寫戰鬥。獨審另逐view重接CardID／metadata，核對1,048筆快照，不沿用初始alias map。

a17 helper、反彈slot68與全部AT／position中間寫入沒有直接hook，依各自唯一來源契約重建，不能補成全量觀測。P10共六次原exec，其後queued wallDamage的精確LR可回到原`execCardDamageTemp`下游；queue payload與排他producer、完整jumptable mode映射仍未閉合，不能單憑先後或同一路徑把它全部歸為P10直接王傷。

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONPATH = 'src'
python -m sanguo.guild_boss check --scenario models/guild-boss1100-jiaxu-support-scenario-20261102-v1.json
python -m sanguo.guild_boss run --scenario models/guild-boss1100-jiaxu-support-scenario-20261102-v1.json --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild1100-jiaxu-support-NEW
```

原庫須符合凍結SHA，輸出目錄須尚不存在；`check`驗完整來源與輸入，`run`才產生新的main＋完整coldCP。本文整理沒有再執行native。C11／125、正式焦點輸入0／14、條件可模擬3／14及A–H0／8均不因本隊增加；P43仍只是來源閉合與這個場景的部分動態端點，沒有升完整P43／P61／P12族或實服接受。
