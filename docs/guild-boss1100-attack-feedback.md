# 軍團1100：韓當偷攻與王複攻，循環在哪裡中斷

這次固定韓當／孫權兩卡的離線實驗，**成功讓原韓當2971偷到150攻擊，但韓當在王下一次複攻前離場，沒有完成「偷攻→王複攻補回資源→再偷攻」**。王本體已知傷害候選7520，終局UI9；它回答的是啟動與生存的瓶頸，不是最佳隊、永動或40回合承諾。

來源日期2026-11-01，Google國際Android0.43.3／102、凍結原庫`31ee9c66…a1e4a`與固定runtime配置候選。使用[預鎖情境](../models/guild-boss1100-attack-feedback-pair-scenario-20261101-v1.json)、[事前問題與判準](../models/guild-boss1100-attack-feedback-prediction-20261101-v1.json)，正常CLI完成1 main＋1完整coldCP，各194個exec，整份gzip逐byte相同。敵585、BP、三值覆寫`[0,500000000,500000000]`、原256項tape、八個時鐘short、Auto與80內部turn上限均固定；仍是明示離線條件，沒有登入、Computer Use、Android模擬器或挑戰次數。

## 原卡、原裝備與全部13個出生技能

輸入為成本43的韓當`card76`／Card66與孫權`card54`／Card17。兩張都是來源中的Lv60、5星；韓當保原銘文2046，孫權保原銘文2200。完整Card14與裝備不變，沒有刪技能、改HP、強制站位、重設counter或為了觸發重抽tape。

|角色|保留的原SkillID／Prototype|這次判讀需要分開的事|
|---|---|---|
|韓當|2964／P60、2969／P60|兩個傷害分支；不是每筆傷害都來自偷攻|
|韓當|2970、2971、2972／P85|有序參數相同，Condition分別a59／a17／a18，必須依原SkillID與真正呼叫範圍歸因|
|韓當|2977／P302、2982／P300|原光環與其衍生效果保留，不把全部增攻或牆傷算成2971|
|韓當|2046／P79|原裝備技能保留，當前HP不能只拿出生面板推算|
|孫權|5／P301、1665／P300|原生命／攻擊光環參與當前數值|
|孫權|231／P3、236／P81、2200／P240|原傷害、條件技能與豪氣均保留，未另拆成空卡|

原王七技7024／7025／7027／2499／7040／1003／7013也全部保留。韓當出生AT926不等於首次偷攻前的當前AT；本場真正讀到的是1361，須保留光環及其他writer的影響。

## 已發生的時間鏈

|UI／原生step|原始事件|機制含義|
|---|---|---|
|UI3／22|韓當進field position0|輸入第幾張與真正場位分開；這次確實站0|
|UI5／64|孫權進field position1|從此才有本場孫權在場的資格背景，不能把手牌當在場|
|UI6／109|王585進field position0|原實例身分與我方兩卡持續追蹤|
|UI7／128|2971原exec168；負magic query169→170允許；兩筆attackChange171→174|王stored／total AT1500→1350，韓當1361→1511；兩者temporary AT均0|
|UI7／131–132|韓當普通命中王；2499／P205反彈1511|韓當HP1775→264，**此時仍活著**|
|UI7／147|另一筆魔法分派的BASE請求1250；韓當HP264→−986，進墓地|這筆才是後續致死鏈，與先前2499反彈分開；最外施放者仍按下述證據界線處理|
|UI7／151|王7024下一次exec|韓當已不在field；此時不能完成以同一韓當作正對來源的複攻|

王7024在UI6亦有較早exec；表中UI7是**首次偷攻之後的下一次**。全場沒有任何`attackChangeTo` API呼叫，沒有觀測到複攻的正寫入。因此本場是D1第一段成立、C1與D2未成立，不能因韓當曾高於王一次就宣稱循環已跑起來。

反彈與死亡分開：2499先以神聖路徑向原韓當請求1511，該段BASE返回1511；後來1250的BASE只返回當時可用HP264，raw HP寫到−986。後一筆的請求／raw減量是1250，可用HP的正回傳是264，兩者不相等。這些端點不能另升為certified gross，也不能說反彈直接殺死韓當。

致死BASE232的raw LR扣除載入基址後為`0x9ddb34`，已回查到保存的完整 `duringReceiveMagicDamage` 原函式，因此其**魔法分派路徑已確認**。當時up Strategy1的原hook及`commands[14]`、原來源行為與這筆1250相容；但最外兵法1沒有相應LR／SP真frame，這一層只能寫來源相容歸因，不能補成已直接觀測的父子鏈，也不能退回說整筆來源都Unknown。

對位另有一個陷阱：韓當離場後，孫權雖在field容器index0，王step151的7024入口附近，孫權卡內部position仍是1，不能視作王position0的真正正對卡。到第三次7024時孫權position才是0，而當時AT960低於王1350。容器slot、卡內position、state與實例身分要分開，不能只看列表第一項推定copy資格。

## 偷攻規則與尚未直接量到的欄位

2971的原參數為`[101,10,5,1,100000,0]`。p1=101要求counter>1，再進共同Condition；本次成功exec入口counter是100003，成功返回後為0，不把它簡寫成「第三回合必放」。a17的來源語義是在同Player field尋找孫權Card17，光在手牌／牌組或曾經在場都不足。

成功段的原`checkCanBeMagic(NULL,-1,85,false)`是對**target王585**的負效果資格查詢。事前Q3寫的「source card+a4」用語不精確：`+a4`屬這次方法的`this／target585`，不是NULL source，也不是韓當。原預測保留歷史，本文採此修正。目標正NoPassive早返回允許、其他負效果抗性及施者的NoMagic／上游跳過是不同層；本場只把真正記錄到的bool=true當觀測。

以當時王getAttack1500，原F32的10%得到150、低於每名100000上限。P85扣王storedAT150，再給原韓當150；它不消耗韓當的HP，也不進王P235法傷放大。原`attackChange`改的是stored欄，`getAttack`是stored＋one-turn的W32和；本段兩個temporary均0，所以面板總攻擊也恰好差150，不能推所有情況都如此。

王7024／P64的`[100,0,99999,0]`只在真正正對的state2角色getAttack高於王時複攻，按選定ATBase1500，上限1500×99999＝149998500。`attackChangeTo`寫stored，沒有先扣one-turn，因此一般情況下不能直接寫「王複製後總AT等於韓當」。它不扣來源AT，來源上確有補回可偷資源的可能，但本場沒有正複攻寫入。

正常觀測器有技能／API配對、counter、stored／temporary／base、完整field與死亡快照；**沒有直接hook a17返回、findOppositeCard的返回目標、P205的+68傷害slot，或AT／position的全部中間記憶體寫入**。本場a17與位置屬真API順序、同owner及完整views支持的來源判讀，不冒稱讀到所有中間欄位。

2499的selected反彈讀+68：原receiveNormalDamage先寫其本次incoming，再queue同一skill。它不是按王HP實扣、也不是無條件按queued exec當下攻擊面板重算；多hit覆寫時須另保Unknown。本段有原normal1511→同2499→原韓當divine／BASE1511的鏈，不能移用成「之後每次反彈都固定等於當前AT」的規則。

## 終局量與本次能回答的範圍

[小結果](../evidence/boss-attack-feedback-20261101/summary.json)中的原王7筆BASE已知候選與正回傳均為7520，原王區間HP500000000→499992480；這個net吻合不會把它升為certified gross。無加成100傷1分的明示假說投影為**72–75**，只比較已知小計作基底及逐call／整場取整，server積分公式仍Unknown，不套1101的2116或蜀／群3%。[逐回合曲線](../evidence/boss-attack-feedback-20261101/curve.csv)與[假說](../evidence/boss-attack-feedback-20261101/conditional-score.json)可直接回查。

這是成本43的兩卡機制啟動實驗，不能拿7520與六卡終局數字直接排行、稱兩核心無用。也不能把死亡前150增攻、既有光環或全部王傷合併成正回饋的單技能收益。它排除了「兩卡照原順序自然就能反覆供攻」這個具體輸入的預期，保留王copy能補資源的來源可能性。

後續先補**生存與時序前提**：原韓當能否活到偷攻後王的下一次複攻機會、屆時真正正對仍是他、孫權仍在field，以及copy後原韓當是否還能走到下一次合格2971。需同一韓當／同一王的D1→C1→D2連續證據，並保留其間所有writer與傷害。這次已知要跨過反彈後僅剩264HP、再遭魔法分派的窗口；最外兵法來源與具體救場手段仍須依其證據範圍處理，不先保證某張免疫或補師必能接上，也不靠重排、改HP或重抽RNG強迫成功。

這兩張沒有法正3289／P236；韓當自己的法傷不會自動觸發隊友法正群療。若未來加入補師或其他資源組件，須先核實施者、入場與回復時點，不能把上一個[法正案例](guild-boss1100-fazheng-mechanism-chain.md)接成未測的永動環。

## 正常離線重跑

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONPATH = 'src'
python -m sanguo.guild_boss check --scenario models/guild-boss1100-attack-feedback-pair-scenario-20261101-v1.json
python -m sanguo.guild_boss run --scenario models/guild-boss1100-attack-feedback-pair-scenario-20261101-v1.json --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild1100-attack-feedback-NEW
```

原庫須符合凍結雜湊，輸出目錄須尚未存在。`check`驗來源與完整輸入，`run`才執行固定main＋完整coldCP；本文整理沒有再執行native。[事前預鎖](../evidence/boss-attack-feedback-20261101/preregistration.json)、[觀測範圍](../evidence/boss-attack-feedback-20261101/observer-coverage.json)、[來源前審](../evidence/boss-attack-feedback-20261101/source-readiness-review.json)、[假設](../evidence/boss-attack-feedback-20261101/assumptions.json)與[完整本機保存索引](../evidence/boss-attack-feedback-preservation-20261101.json)分列，原raw／journal留本機不刪；不是為每次解釋再複製大檔進Git。

本批不新增P85／P205完整族接受，也不擴大P64既有接受範圍；C11／125與焦點正式輸入0／14不變，不是新實戰或server校準。原提案、未觸發條件及Unknown保留。[作者實際分析](../evidence/boss-attack-feedback-20261101/actual-mechanism-analysis.json)與[重新獨立直接審核](../evidence/boss-attack-feedback-20261101/actual-independent-review.json)分開保存，不由本頁的來源解釋代替。

<details>
<summary>審查來源與曾發生的目錄混用</summary>

先前分工未給精確獨占路徑，造成作者與審者共用輸出目錄；早期把作者1336項稱為獨立審核的說法已撤回，原檔與錯誤讀取稿保留。隔離目錄後，作者以140項新核對補完自己的分析，並明示沿用其原1336項；另一審者另寫程式直接核對原輸入／raw／views／journal與來源，1716項通過，未匯入或沿用作者1336程式。因曾看過作者結果，這是披露後的重新獨立直接審核，並非盲審；沒有為此新增native。完整沿革與雜湊見保存索引及該次審查收據。

</details>
