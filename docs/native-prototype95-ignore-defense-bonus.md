# 正式可攜入口的來源說明

本文件依真正獨立95完整selected審核作可攜說明；發布狀態以root整合收據為準。原004的完整pending/fullFalse全文、所有更正與失敗時期均保存在sourcearchive。大型ELF、原生gzip／完整trace留在原本機outputs，不隨此文件或archive攜出，也不冒新clone可重跑。

# Prototype95：忽略物理防禦旗標與條件攻擊加值

本候選取得日為2026-11-01，適用 Google0.43.3 原包與2026-10-31更新快取兩份固定 manifest、原生 ELF `31ee9c66…a1e4a`。兩版各22個完整原始定義、10個新主終局與2次完整 checkpoint 已整理；**完整selected域已由真正獨立12項審核接受，派生full=true／+1；正式C9底帳尚未由本稿修改**。作者只讀 root 完成的保存結果，沒有追加 VM、實機、帳號或 Git 操作。

## 這個技能的兩段行為

真正類別是 `ActiveSkillAttackIgnoreShieldEx`。C1 `0x9f59a8/88B` 在晚綁配置之前，不讀參數、不等對手，也不等 exec，直接把持有者 Card 的 `+0x21/+0x22` 寫成 `0x0101`。這是 Card 的兩個旗標；不是 Skill `+0x21` 的 ConditionStar。C1 的 priority0、counter99999、magic=false、原 Summon=false 與 enable 欄分開；factory 仍會套用真正配置。選定22列三個條件欄均空，故沒有另造 Summon 分支。

第二段是普通技能時段的 exec `0x9f5a00/752B`：先檢 config／owner／至少兩參數，再用 owner 所在玩家的真正 `findOppositeCard` 找當前對位。掃那張卡完整 raw 技能向量，只要有 Prototype200、203、206、207 任一類，再執行共同 Condition helper；成功後播放技能名、走原效果分配路徑並對 owner 呼叫 `addAttackBonusOneTurn`。對位不存在、向量空或沒有四類，就在 helper／技能名／加值之前返回。

這個 qualifier 只看 raw Prototype 存在；不另讀對方該技能的 enable、NoPassive、目前 Condition 或本次是否真的減傷。零加值或沒有技能名不代表整個95無效果，因為 C1 寫旗標是獨立行為。本批34個真正普通 exec 窗口均在 `LR0x9dbf90`，完整 enter／return 有保存。

## 全部選定定義與來源

兩份完整 raw attrs、ordered children、原節點位置和 typed Card／裝備 registry 引用保存在[原選定來源](../evidence/native-prototype95-selected-source-20261101.json)，本候選逐列保存在[22／22覆蓋表](../evidence/native-prototype95-sourcearchive-20261101.json)。兩版數值相同，不接受第三版自動繼承。

| SkillID | 有序 `[param1,param2]` |
| --- | --- |
|212、213、214、215、216|[80,1]、[90,1]、[100,1]、[110,1]、[120,1]|
|397、1079、2202、3510|各[40,1]|
|1142|[0,0]|
|2267、2523、3195、6763|各[100,1]|
|3191、3192、3193、3194|[20,1]、[40,1]、[60,1]、[80,1]|
|3374、3375、3376、3377|[10,1]、[20,1]、[40,1]、[60,1]|

param1 十個 literal 是0、10、20、40、60、80、90、100、110、120。唯一 param2=0 是1142，平坦值也為0；其他21列都是 param2=1 百分比。95沒有按 ID 或 param1 literal 分流，param1>100仍是百分比，不是62族101／202冷卻碼。直接新窗口涵蓋212、1142、216、2202；其餘定義沿同一完整 C1／exec、完全相同條件和唯一數值分支做來源縮約，沒有聲稱每列另跑一次 native。

兩版各48張Card記錄、207個選定技能群內出現位置，沒有 Skin 引用；Ins registry 為2202／2267，Rune registry 為6763。registry不證玩家持有或裝備合法。呂綺玲文字的 HP 段涉及共存43，95本體不寫HP，不能把描述整段都升為95語義。

## 觸發、共同阻擋與實際順序

95由 `BattleCard::execBattlePhaseSkill` 的真正虛擬 call `0x9dbf8c` 執行，回傳位置 `0x9dbf90`。共同caller先處理 null、主動類／Summon，再處理 owner `+0xa4`、NoMagic／NoPassive與 nonmagic gate `+0xb1`。95的 magic=false，因此正值 NoPassive8／nonmagic gate 能阻擋 exec，NoMagic4不在這條阻擋分支；95自己沒有呼叫 `isCardCanAttack`，不得套用40本體的 NoAttack早退。

本批在真 state2／原控制階段用原 `receiveAffliction(8,1)` 人工給正值 NoPassive：同一次 gate 沒有95_enter，Card兩旗標仍1；之後原碼清除／後續時段可再次執行。f32格另用原API給正值 NoMagic4，仍觀測非magic95真正 exec。這些是明示人工 API 狀態控制，沒有當作玩家合法狀態 producer，也沒有手寫 runtime 欄、iterator或效果。

所有選定 Condition／ConditionStar／Summon均空，成功 helper 仍把 counter設0；不代表把 helper略過。22個 qualified 窗口均有原 helper真回true、技能名、加值；12個 unqualified 窗口均無這三者。對位找不到同樣早退有完整來源，未另加一場只為跑空對位。

原 `Card::getSkills` 先產 base／skin群、Ins、Rune，之後 `BattleCard::initSkills` 會按原 priority排序。本候選保存排序後實際向量與原技能multiset；不把未排序的來源順序強加給執行結果，不按 SkillID重排。本批同priority216確先於2202執行，這是保存事件的順序。

## 當時攻擊、f32取整與同族疊加

param2=1時原 `getAttack()`讀永久AT加當回合tempAT。signed32 param1和當時AT各轉f32；先f32 `param1/100`，再f32乘AT，最後 `FCVTZS W1`向0取整。不能換成整數比例。param2!=1時直接傳param1；本selected域只有1142的0。

`addAttackBonusOneTurn`先用32bit ADD得到新temp，再比較32bit永久+temp的signed值；負時把temp改成負永久，總AT下限0。這個wrap／clamp是原指令來源，不是無限精度運算；本批沒有把任意溢位或NaN／Inf當成玩家輸入。

人工數值格由原 `attackChange` 準備，原 getter 真讀AT=3355404、temp=0。216的120%得到4026485（整數有理數會錯成4026484），之後 getter真讀7381889；2202的40%得到2952755，總AT=10334644。兩筆在同一原動作，沒有中間clear。這是受控邊界，不是70級自然養成；原Card30五星全部技能 `[50,402,216,2202]`保留。Skill50是Prototype250吸血；不能誤把它當Skill250／Prototype3火焰，也不以NoMagic掩蓋不存在的火焰問題。

甘寧21五星原技能是 `[50,306,842,1142]`。842／77完整保留；兩版各出現三次1142 qualified 窗口、原 addBonus入參0、技能名／helper均有真caller。1142的零平坦不等整族noop，更不等C1旗標未作用。原source-first readable001提838／77，是其他星級ID；該原件保持，這裡明示使用真正凍結五星842，不回改先驗。

## 忽略、防禦、護盾及效果邊界

95與334都寫Card21／22，完整203／206／207與200 consumer源分別看這些旗標。95百分比加值還需自己的對位qualifier，不由334的存在自動成立。`+0xa8`護盾池先於後面type2減傷階段扣除，這兩旗標不表示越過該池；既有334／203／206／207真controls和盾prefix依原scope引用，本批沒有重跑，也沒有把334 exec入口當95入口。

qualified95還走原效果物件／技能名分配路徑，本批都由原caller執行到終局，未stub或省略該效果。這只證離線原碼與現有依賴域，不證Cocos畫面完整播放。新的測試不另造未選定驅散或某個泛化抗性矩陣。

## 到期、死亡、重入場和新owner

加值位於Card tempAT `+0x80`，原動作phase2的 `attackBonusOneTurnClear`清零。本批保存temp_zero_store；必須真到該phase才要求此hook，不能把先死亡／終局當作clear已發生。Card21／22與Skill counter／tempAT分開；不因reset計數就宣稱兩旗標被清掉。

原袁紹212正例在已完成動作及temp=0後，以原 `dieCard`／`reviveCard` 人工介入；grave state3→revive state1，同Card、同技能向量及同212 instance保留，後來又有qualified原95。這是原API生命週期回歸，不是自然致死或玩家合法復活來源。

真正100格保持左慈64初始完整群 `[2868,2869,3221,6034,2870,2875,2880]`。原缺p4死亡鏈是 lethal9→原2869／346→2886／100，100 exec LR`0xa05698`、owner已state3；不是硬要求預置卡初始2868／Summon發動。donor30與新30不同instance，舊／新212亦不同，新212 owner指向新Card、counter99999／magic=false，新Card兩旗標1。此格只接受新owner／新skill出生及原分流，不聲稱新owner再觸發qualified加值，也不稱整Card14繼承。原missing-p4路徑的欄位重建與Rune邊界沿原來源，不泛稱全Prototype100。

65真selector先要求magic，95 magic=false，故這個selected族的65copy不可達；不捏正例。D2 vtable實際是 `PrototypeSkill::~PrototypeSkill` `0xa075b4/40B`，不是ActiveSkill D2；其原碼只處理自身vptr／vectorbuffer，不讀owner38或寫Card21／22。這個精確源結論不冒充動態D0／D2見證，也不泛化外層remove清旗標。完整reset／remove／死亡源與本批API重入分層供獨立peer判斷。

## 新原生結果與舊證據分期

| 固定case | 每版主步數 | 保存見證 |
| --- | ---: | --- |
|袁紹212／對位4、NoPassive及同instance死復|160|4個qualified95、正值gate阻擋、phase2清零、後來重入觸發|
|袁紹212／不合格對位220|101|4次95原exec，沒有helper／名稱／add|
|甘寧原1142平坦0|135|3個qualified窗口、842／77保留、add0|
|216→2202 f32、正值NoMagic|50|兩筆原getter／加值；每版另1次整結果CP|
|346→2886／100新30／212|49|真state3 caller、新owner／新skill及旗標；不宣稱其後加值|

兩版合計10個主終局、2個額外整結果CP，共12end。主格34個95窗口／22次加值／14次C1，另兩CP合計增加4個窗口／4次加值／4次C1；全部12end合計38／26／18，與主格口徑分開。每版完整CP的first／second全結構及兩份raw gzip逐bytes相同；不是只比終局。原始input、sourceCard14、排序後技能向量、trace、全部events及terminal在[保存矩陣](../evidence/native-prototype95-saved-case-matrix-20261101.json)所列原檔，數學／次序再核在[窗口](../evidence/native-prototype95-sourcearchive-20261101.json)。

舊cache圖鑑六場16個95 exec入口只重用其原scope：沒有qualified效果或95 LR hook。新10主格的原observer／oracle已先凍結並獨立readiness；不是把舊六場升格。執行001兩條固定技能oracle矛盾、002真runtime pin缺口、兩份BLOCKED與原pure結果都保留。003只新增兩個pin測試與真 --check，原002保存16pure／四synthetic branch不是003重跑18項。root最早host preflight因maxconcurrency誤期待1而在任何child／VM前失敗，parent002修host讀法，實際仍serial1；原worker003／prereg003不變。詳見[來源與失敗時期](../evidence/native-prototype95-source-epochs-20261101.json)。

每格初始化開始後180秒absolute deadline含main、CP、oracle與序列化；冷8表config另計，原loader100m、一般原call預設2m。最多3000microsteps／50000events／nativeTurn32，原tape `[100]×256`、牆60000／60000。完整raw先保存再驗oracle，候選序列化後再deadline檢查才加入passed summary；不是OS硬即時限制。沒有刪原技能、手寫旗標／HP、iterator、fakeEffect或重試換輸入。

## 完整族候選與未知

原004按既定12項提供的證據，已由獨立peer `f2487ff6…14178`完整接受此selected域；本稿只依真peer作outputs接受派生，正式提升與發布仍由root另處理。未測每個p1 literal一次的理由是同一完整原exec沒有ID／p1分支，selected條件完全相同，數值literal逐列保留；這不是只靠factory存在。動態D0未觀測、新owner後續qualified效果、第三版、玩家持有／裝備合法、server／實服、畫面與未知「附身」均不擴大。非空initial extra仍blocked。29正式Unknown、9個native子條款、正式C底帳與查詢均未由這份outputs候選修改。
