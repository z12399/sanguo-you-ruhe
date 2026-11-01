# P43力量增長：來源機制手冊

P43的真類別是`ActiveSkillPowerup`。它在一次合格執行中，先決定增量，再選取目標，最後直接改storedAT或current／maxHP；沒有另外掛一個定時增益物件。按施者base比例增加攻擊，也不會因當前攻擊已提高而自動複利。

這是2026-11-01整理的**來源規格**，適用Google國際Android0.43.3／102、凍結原庫`31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a`，原包與2026-10-31快取候選分版保留。兩份manifest各277個P43定義、九種來源形態；338持有快照涉及61實例／31CardID／42SkillID／75出生槽、七種形態。完整族仍**C11／125，P43未接受**；本文沒有新增native／VM／ELF運行或實戰。

## 證據怎麼讀

|標記|本頁的範圍|
|---|---|
|使用者提供|研究主線是魔王與軍團邪神，用持有卡理解機制鏈；不是為本頁新增遊戲數值。|
|已確認|指定配置的原始定義、已保存完整原函式的資料流，以及既存案例中另列的實際觀測。來源與動態觀測分開。|
|待驗證假設|某張增長卡是否及時選到韓當、是否跨過致死窗口，以及整卡加入後的傷害／時序效果。|
|未知|完整Condition複合語法、部分生命週期／ABI、極值、自然抽選與實療、server合法輸入／gross／積分公式。|

來源獨審已分批通過2,462項完整資料／持有回查、251項45個完整函式核對、11項賈詡P61／P10窄域核對。這些是**來源核對**，不能當作277定義都動態測過，或完整族12項驗收已通過。原錯誤group key曾把Summon標籤反向命名；依原raw判式，正確口徑是每版**247項`Summon=''`普通階段、30項`Summon='1'`入場技能**，原核對結果與來源未因此重跑或改寫。

## 五參數先分三個問題

原factory case`0xa3a48c`建立88-byte物件，constructor`0x9ea27c`設Prototype43、priority0、magic1與初始counter99999；專屬exec是`0x9ea2cc`。它不同於P44的`ActiveSkillPowerupByHP`，也不同於330／331吸收。

exec先要求config、owner存在，且至少有五個signed32參數，再呼共同`checkSkillCondition`；不合格就不進效果。所選277定義的p1皆為正數12至500000，p2只有0／1、p3只有0／1、p4只有1／2／5、p5只有0／1／2。這些是本來源域，不能擅自推廣其他非零值、負值或缺參數。

|參數|來源語義|
|---|---|
|p1|固定增量，或百分比的分子。|
|p2=0|固定量：p1先轉F32，再由`FCVTZS W20`轉signed32。|
|p2=1|比例量：p3=1讀施者`HPBase`，否則讀施者`AttackBase`；F32算`p1÷100×base`，再轉signed32。|
|p3=0|呼`attackChange`增加目標storedAT。|
|p3=1|呼`hpMaxChange`；正增量同時增加目標currentHP與maxHP。|
|p4|僅p5=1時是選取目標數／Count；self與highest分支不用它。|
|p5=0／1／2|依序是自身／同Player場上抽選／同Player場上最高總AT。Player是戰鬥同邊，與魏蜀吳群國別分開。|

比例量在**選目標之前只算一次**，不是逐目標讀各自base，也不是讀施者當前AT或maxHP。若沒有其他writer改base，同一技能每次成功執行仍加同一額；storedAT已成長不會讓下次P43比例量自動變大。這裡的「base不變」只指P43本身不寫它，不能外推所有初始化、複製或其他writer永不改base。

例如僅為解釋公式，若施者AttackBase固定1000，20%來源在F32／轉整數後每次加200；即使storedAT已從1000變成1200，下一次仍是200，不能改按1200算240。這是可手算的公式示例，不是新增原生案例或持有卡面板。

## 九種形態與持有範圍

下表每版定義數合計277，持有不同SkillID數合計42；不是277套獨立算法，也不是完整族已驗收。表中的「場上」仍須套後述原抽選與狀態規則。

|p2／p3／p5|來源形態|每版定義數|持有不同SkillID數|
|---|---|---:|---:|
|0／0／0|自身固定storedAT|33|4|
|0／0／1|場上固定storedAT|29|2|
|0／0／2|最高AT角色固定storedAT|15|0|
|0／1／0|自身固定current／maxHP|65|15|
|0／1／1|場上固定current／maxHP|75|9|
|0／1／2|最高AT角色固定current／maxHP|10|0|
|1／0／0|自身依施者AttackBase增storedAT|16|7|
|1／0／1|場上依施者AttackBase增storedAT|6|1|
|1／1／0|自身依施者HPBase增current／maxHP|28|4|

兩種highest形態共25項，均不在當次持有出生SkillID中。其中20項有直接CardBase來源：戲志才167、張寧178、曹嬰183；3707–3711另五項沒有直接CardBase出生引用，其用途不補猜。尤其「最高AT角色增加HP」依然選最高AT，**不是最高HP**。

持有來源可支援別人的HP分支另有11實例／7CardID／9SkillID，全部是固定量的field抽選：1680、1600、1474、1631、1428、2364、2368、2365、3394。這個數量不是11個不同算法，也沒有持有的highest定向HP或依施者HPBase比例給別人的分支。自身HP另排除19個SkillID：15個固定量、4個比例型（391／1239／1241／1268）；它們不能直接拿來補韓當。完整原裝備與有序birth不由本頁重建或精簡。

## 寫到哪裡，何時可能被還原

`getAttack`讀stored＋one-turn temporary的W32和。`attackChange`改`+0x78`的storedAT：W32相加後，signed負值夾0；AttackBase`+0x7c`與temporary`+0x80`不由此呼叫改動。P43沒有呼`addAttackBonusOneTurn`，正常phase2的`attackBonusOneTurnClear`只清temporary，不能因此把P43 stored增長也說成回合結束消失。

正`hpMaxChange`改maxHP`+0x8c`，並把同一增量加到currentHP`+0x84`；HPBase`+0x88`不變。它不是`receiveHeal`，不因目標原本滿血就整筆溢補，也沒有在這個正值域支付或自扣HP。它也不會單憑「增加生命」就進330／331的incoming傷害吸收路徑；既存3394`[200,0,1,5,1]`的+200是這條P43路徑，吸收增攻則由另一組技能與傷害query決定。

|邊界|已保存來源支持的行為|不能外推的事|
|---|---|---|
|普通臨時AT清除|清`+0x80`，不因此清storedAT。|不保證其他writer不改storedAT。|
|`resetAttribute(false)`起始分支|maxHP還原HPBase、清temporary；不在該分支把storedAT／currentHP還原base。|不能自行補一個來源未寫的currentHP clamp；後續共用reset／remover仍須保留。|
|`resetAttribute(true)`|另把storedAT／currentHP還原base，maxHP也回HPBase；後續共用處理照原流程。|不能承諾增長跨所有reset、死亡、復活或copy保留。|
|P43本身|沒有專屬duration、到期或reset override；合格普通階段可再次執行。|完整重入producer、物件生命週期與所有上游拒絕狀態未全域驗收。|

## 目標、Count、Condition與入場時機

self直接作用施者。field呼`chooseCardsInField(p4,NULL)`：NULL沒有排除施者，也沒有優先選韓當。原field容器存量≤p4時走`getAllCardsInField`快路；否則收集非NULL、state2候選，再由原`chooseCards`逐抽取tape、移除已選候選，按位置插入結果。因此候選集合、容器內容、場位與RNG進度都要保留，不能把快路條件偷換成所有非標準場景皆「合格候選≤Count」。

highest呼`chooseOneCardAttackHighest`：只比較state2的signed總AT（stored＋temporary），嚴格較大才換；平手保留field順序中首個合格項。這個helper本身不抽RNG，但整場之前的抽選仍會影響場面。

Count／p4是目標數，不是施放次數。P43 exec本身沒有獨立done／counter冷卻檢查；共同condition成功會把counter清0。constructor初始counter99999，不能因此解讀成99999次效果，或替它補「每三回合」等冷卻。

每版214項Condition空、63項非空。共同helper會重算技能`+0x24`的條件星數；3256–3260另有`Condition=a77`、`ConditionStar=1`，當config`+0x88`非零且技能`+0x21`旗標合格，P43對已轉signed32的增量再作W32星數乘法。它不能按「將緣」名稱或粗略角色數量代算；複合token解析、匹配實例／星數累積與全部成敗配置仍列未知，逗號條件不先改寫成猜測的AND／OR。

普通`execBattlePhaseSkill`按實際技能vector cursor走，跳過Summon旗標，並受`+0xa4`及NoMagic4／15等gate影響。P43是magic1，不走非magic的NoPassive分支；這不代表整個技能階段不受其他上游狀態抑制。priority、名稱、NE或效果tag相同，也不足以省略原SkillID／有序參數／Condition／完整vector與RNG，或斷定效果與時序相同。

`Summon='1'`走`onGotoField → triggerSummonSkill → execSummonSkillInList`，消費的是該次排入的list node，不是刪掉P43物件。它是這次入場排程的一次執行，不能當每回合的普通技；也不能誤寫成整場無論重入都永遠只一次。持有1268／1631／1680屬這個來源域，完整重入與拒絕等價尚未新做動態驗收。

數值須保留原F32中間值、`FCVTZS W32`向零轉整數及W32星因子／加法；不能用Python無限整數或最後才一次取整替代。極端溢位、浮點異常、非標準field與負tape／index未獲新增驗收；本頁正值配置域不提供這些範圍的補猜行為。

## 賈詡card104：入場增長與原銘文治療分開

此例只取凍結持有`card104`／Card49賈詡，原Lv60／5星／evolve4，原bless116、inscription2053、rune0、skin0。完整birth順序是**1621／P302、1626／P10、1631／P43、2053／P61**，不得刪掉光環、控制、普通攻擊或裝備副作用，將整卡加入冒稱純P43處理。

1631的原參數是`[1400,0,1,5,1]`、Summon=1、Condition空：在其入場執行時，按當時同Player field最多選五名，對選中者current／maxHP各加1400，HPBase不變。晚到、仍在hand／deck、已離場的韓當不會事後補發。是否覆蓋當時全部原三卡，仍須保留實際容器、spawn與狀態。原XML`Pre=2`是配置來源，338沿用出生收據沒有birthwait欄；不能把Pre直接寫成已量到的入場wait、首次UI或必定比韓當早／晚。

原2053／P61則是`ActiveSkillMultiHealEx`，參數`[600,3,100,0,10000,8]`、普通階段、Condition空，與1631有四個關鍵差異：

1. 原exec在找目標之前先呼`getRandomValue(100,1)`作p3=100的gate；100%仍消耗RNG，沒有可治療目標也可能已耗gate。
2. 呼`chooseCardsHpNotFull(3,NULL)`，只選同Player、非NULL、state2且signed currentHP<maxHP的卡；NULL不排除賈詡自身。它沒有P43 fieldcount≤Count的getAll快路，即使最後全選合格目標，也逐個消耗原抽選RNG。相同初始tape不等於相同消耗位置。
3. 非空目標list之後才進共同condition。對每名recipient，在迴圈內重新讀施者當時`getAttack`，以stored＋temporary總AT按原F32算`600＋8%×施者總AT`，最後才`FCVTZS W1`交給`receiveHeal`。它不讀施者AttackBase或受療者AT，也不是整次exec先固定一筆總AT。2053的p4=0走這個flat＋currentAT分支，**不使用p5=10000作cap**；p5屬另一個percentHP分支的限制，不能跨分支套用，原六參數仍完整保留。
4. 請求量不等於實療。須由同一原`receiveHeal`範圍的currentHP前後差與實際HP寫入判定實療，保留滿血溢出、拒療、死亡與中間writer；不能把raw W0／X0當原生「實際回復量」，未證其返回語義就留未知。

原1621／P302與1616子技的攻擊附加重傷來源仍在；1626／P10的亂武、原普通攻擊及其RNG也保留。P10選敵、neighbor與queued mode2路徑會改變敵傷／牆傷及事件；沒有neighbor時的queued consumer終端不在這次窄域閉合，不能預填自然王傷。賈詡為群，不因加入就算新增一張吳國卡，也不能沿用舊隊當前AT、HP與反彈量為不變常數。

## 增maxHP也會增加1100王7025的成本

[既存韓當／孫權兩卡案例](guild-boss1100-attack-feedback.md)曾見原韓當反彈後剩264HP，再遭1250魔法分派而離場。只在所有其他writer、AT、來襲量、命中與時序都不變，且生命確實先落到同一韓當的反事實裡，`264＋g－1250>0`才給出整數g至少987；它不是新自然對局預測。

1100王7025又會按目標maxHP的50%作傷害請求。如果1631的+1400發生在同一筆7025之前，且沒有reset或其他變動，舊maxHP6550→7950會讓該請求3275→3975，增加700成本。因此這個限定算式只有淨多700可用生命：原反彈後264→964，仍低於1250，尚需其後、致死分派之前至少287的**實際currentHP增加**才能嚴格留正。若增加發生在不同時點、有別的傷害／增益／反彈或新目標，上述算式就不能直接沿用。

所以1400不能全部當淨生存；2053也只有在施放、受傷field資格、抽選、gate、HP上限及時序都容許時才可能補到這個窗口。新增卡還會改場位、孫權資格、光環、控制與tape消耗，不能由來源量直接保證救活、完成偷攻→王複攻→再偷攻、最佳配隊、永動或40回合。

**初稿歷史截點（2026-11-01）：**當時唯一新情境準備方向是依序`[card76韓當, card54孫權, card104賈詡]`、成本64，保各卡全部原birth與gear；「尚無這隊的新native結果」只適用該初稿時點。後續已於台北2026-11-02 00:00:22完成唯一固定main＋完整coldCP，結果另見[賈詡支援的實際窗口](guild-boss1100-jiaxu-support.md)。本來源手冊不把這次結果回填成原先已知，也不由一隊觀測提升P43全族接受。原問題仍依1631是否及時命中原韓當、7025後2053是否有實療進入致死窗口，以及同一韓當的D1→C1→D2分開判定；死亡、補錯人或太晚同樣是有效結果，不能為成功重抽tape或改裝。

## 原始來源與尚缺驗收

正式小型索引已保存[機制來源圖](../models/prototype43-powerup-source-20261101-v1.json)與[持有HP支援完整資料](../models/boss-owned-HP-support-source-20261101-v1.json)，分別與原map002的24,152 bytes及原持有附錄56,168 bytes完全相同。原始資料與函式的[來源handoff](../evidence/boss-support-jiaxu-20261101/source-map-handoff.json)、[資料回查](../evidence/boss-support-jiaxu-20261101/source-data-review.json)、[函式窄審](../evidence/boss-support-jiaxu-20261101/source-functions-review.json)及[獨立總結](../evidence/boss-support-jiaxu-20261101/source-map-review.json)分列；[賈詡治療／控制邊界](../evidence/boss-support-jiaxu-20261101/source-heal-boundary.json)、[Summon標籤更正](../evidence/boss-support-jiaxu-20261101/source-label-erratum.json)、[HP附錄更正handoff](../evidence/boss-support-jiaxu-20261101/HP-source-handoff.json)與[HP支援原說明002](../evidence/boss-support-jiaxu-20261101/HP-source-notes.md)保留各自範圍，不把原收據的歷史pending字樣改成當時已接受。

本機完整來源在`outputs/boss-prototype43-source-map-20261101/`：`handoff002.public.json`定位`mechanism-map002.public.json`，四份`source-index*.public.json`定位45個完整函式及原始行號／SHA。原10欄的兩份277-row JSON與可逆gzip在其`local-data/rows-*.full.json[.gz]`，沒有以本頁摘要取代；definition／owned-focus索引保留全部ID、有序參數、直接Card引用與birth。這些本機raw不是Git讀者已取得的完整附件。

來源獨審在`outputs/boss-prototype43-and-HP-prerequisites-independent-20261101/handoff002.public.json`，包含標籤erratum；賈詡補充是其`p43-source/heal-boundary001.public.json`與四個完整source函式。持有HP附錄在`outputs/guild1100-attack-feedback-HP-prerequisites-source-20261101/handoff002.public.json`、`README002.md`與原56168-byte`owned-HP-support001.public.json`；原稿與self19計數更正分版保留。

完整P43接受仍缺共同Condition grammar／ConditionStar的人讀閉合、完整繼承vtable／ABI與producer生命週期，以及比例／flat數值、抽選／highest平手、Summon／普通gate、reset等選定原API端點和有界main／完整coldCP、12項獨立完整語義判定。既有3394+200觀測不能代替持有七形態或九種全來源形態的動態驗收。本頁整理不升C12、正式焦點輸入0／14、條件可模擬3／14或A–H0／8；server合法性、gross／積分仍未知。
