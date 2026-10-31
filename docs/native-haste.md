# 神速的等待／入場機制與「附身」待對應

日期：2026-10-31。本批將確定的神速綁成[原生機制fixture](../models/native-haste-0433-v1.json)與[可重播測試](../tests/test_native_haste.py)，機器結果及逐來源查詢見[證據](../evidence/native-haste-and-possession-0433-20261031.json)。全部在隔離ELF運算；沒有操作遊戲、修改既有銘文、改寫wait／技能旗標或替換任何原生效果。

## 精確身分與版本

原包及快取的「神速」均為Skill2201、Prototype62、原生類別`ActiveSkillCdReduce`，參數`[100,3,1]`、Summon=1、priority0。它在Inscription.xml中為銘文2201、rare5、section3，沒有CardBase各星直接引用；不能把它當某張武將的固定星級技能。裝到人工Card220是本批的機制輸入，不宣稱這種裝法玩家合法或已持有。

兩快照的同族分別有45／46列，涵蓋文鴦無妄1252–1256、諸葛恪催令3359–3363、臧霸hidden6024–6026及其他劇情／造型列。完整各星、卡牌、skin、銘文／符文引用均逐來源保存；同一Prototype不表示所有名稱、參數及來源相同。

造型知天6302在原包為`[100,3,1]`，快取改為`[100,2,0]`；6303原為Prototype60傷害元件，快取改成62的`[100,2,1]`。兩個版本並存，沒有把原包的最慢加速3與快取的最快／最慢加速2混成同一配置。

## 有界的可執行規格

Skill2201在上場時由原始`onGotoField`排入降臨技能佇列。輪到該技能時，原始exec依序執行：

1. 檢查config／source及至少3個參數。p1=100仍先消耗一個原生tape byte，再判機率；空手牌亦會先經過這一步。
2. p3=1走`chooseOneCardSlowestInHand`；同族p3=0走fastest。兩者使用目前準備區的wait，不是卡面原始Pre。相同wait用嚴格比較保留第一張，沒有平手抽樣。
3. 有對象後才檢查技能條件，然後呼叫原始`changePrepareTurns(-p2)`。這個helper先做signed32 addw，再把負結果清為0。
4. 對象wait≤0時，立刻呼叫`specialSummonCard`。若原生field deque size已為5，該函數返回；等待已降到0的卡仍留在hand，不會回滾等待值。

因此這裡的「加速3回合」是立即扣3個等待值，不是安裝一個持續3回合的加速狀態。原卡與技能物件保留；成功特殊入場把原本hand內的Card指標移到field，再走其`onGotoField`。降臨佇列執行後刪的是佇列node，技能仍屬於source技能vector；正常主動技能phase會略過Summon旗標，沒有每回合重放神速。

這是有界規格：機率輸入為p1=100／55；成功等待變化只驗p2=2／3、p3=0／1，以及由原生抽牌取得的wait0–4。p55失敗案例的p2=1沒有進入等待變更。fastest的原生初始比較值為99999、slowest為-1；不能把本批正常域的「第一個極值」外推到任意畸形／極大wait。p1>100的冷卻、p3其他值的隨機分支、ConditionStar、沉默／封被動、重上場與複製繼承仍未在這份fixture驗收。

## 真正發生的等待變化與入場

3項測試方法首輪通過，含兩配置各8個原生API情境，共16個情境及16次checkpoint重播。準備區由原始`drawCardFromDeck`建立；它會先遞減舊hand再抽新卡，因此例如依序抽Pre4的Card2和Pre3的Card58，就得到`[3,3]`的平手，完全沒有host改wait。

| 情境 | 原生結果 |
| --- | --- |
| hand等待`[0,4]`，神速slowest | Card2從4降到1，留在hand |
| 同一hand，fastest技能738 | 第一張wait0的Card4被選中並立即入場 |
| hand等待`[3,3]` | fastest／slowest均選第一張Card2；平手不另耗RNG |
| 只一張wait1 | 神速在同一次exec中將其降到0、移出hand並入場 |
| 空hand | 無等待變化／入場，仍消耗一次p100機率RNG |
| 無妄1252的p55，tape100 | 進入exec但未改等待、未入場 |
| field已有5張 | 目標wait1→0，特殊入場被容量閘擋下，卡仍在hand |

另有兩個完全自動案例，各至native end126個microstep，再各checkpoint重播，共4次完整運行。原始牌序為`[Card220+神速、Card4、Card58]`，保留原卡全部技能。native turn5／phase1／microstep21先讓兩張已就緒卡依序`onGotoField(220)、onGotoField(4)`；下一microstep22的phase2才執行神速，依序觀察到：

```text
神速exec(source220)
changePrepareTurns(Card58, -3): wait3
specialSummonCard(Card58): wait0
onGotoField(Card58): wait0
```

這證明原本就緒的一批先完成放置，降臨技能再讓第三張卡於同一個技能microstep入場。兩profile整場只執行一次Skill2201。本批沒有以此推成所有新卡的當回合攻擊、全部佇列優先序或所有重入場情形均已驗證。

API情境是明示的原生方法介入；自動案例才是從初始牌序不介入地跑到終局。兩種計數分開。checkpoint比較包括這些已記錄的snapshots、wait／zone、haste觀察、exec計數、技能名稱及傷害觀察，不冒稱完整VM位元或實服一致。

## 「附身」仍為Unknown

對原包及快取各52份XML逐attribute／text搜尋，也移除cg色碼後再查：附身、附體／附体、上身、憑依／凭依、附魂、寄生、奪舍等字面與英文候選均未找到可確定SkillID的命中。native全定義symbol另查posses、puppet、parasit、fushen、futi、spirit等；attach命中的是IME／Spine等附掛名稱，沒有據此綁技能。

最接近字面的Name只有「附命」7005，Prototype64、`[100,0,9999,2]`，Card571貂蟬各星引用，文字是複製最高攻隊友AT。孫魯育背景亦出現「傀儡」。這些不是「附身」的alias證據。本批保留使用者詞彙與`skill_id=null／prototype=null`，不把化身、技能複製、屬性複製或離間拿來替代。查無命中只限所列來源，沒有宣稱整個遊戲不存在這個機制。

## 重建與界線

設定既有native dependencies及`SANGUO_NATIVE_LIBRARY`，將`SANGUO_HASTE_CAPTURE`指定尚未存在的新目錄，再執行`python -m unittest discover -s tests -p test_native_haste.py -v`。原始逐來源查詢、18個gzip結果及log在`outputs/native-haste-20261031/`，公用收據逐檔保存SHA、原始函數與完整查詢索引。

這是原生語義與人工回歸，沒有新增實戰觀測或把正式Unknown升為Verified，也沒有據此提供配隊結論。神速的已測域可繼續建模；「附身」待有確定來源再接，不阻止其他機制前進。
