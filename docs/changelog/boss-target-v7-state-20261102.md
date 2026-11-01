# 3d7106 時期的 prepared／target 現況原文

這是2026-11-02新增11場原生驗收前的四份文件全文快照，數字保留當時範圍；現況見[儀表](../full-game-model.md)。

---

## README.md

# 三國又如何：戰鬥與卡牌模型

以可追溯資料、離線原生戰鬥與獨立審核建立可理解的遊戲模型。目前主線為魔王與軍團邪神，目標是比較完整隊的王本體累積傷害、成長與生存條件；全遊戲建模尚未完成。更新：2026-11-02（Asia/Taipei）。

## 現況

| 項目 | 現行狀態 |
| --- | --- |
| 完整門檻 | A–H整體0／8；[逐項儀表](docs/full-game-model.md)列出已完成子域與缺口 |
| 焦點敵方 | 正式輸入接受0／14；條件可模擬3／14：軍團1100、1101及週六1015 |
| 技能理解 | 11／125個選定Prototype完整可讀規格已接受；兩凍結配置307／310個精確定義、聯集311，其他族不自動繼承 |
| 玩家來源 | 338持有實例固定profile出生／成本有界核對；完整配裝及實服合法性仍有缺口 |
| 運算 | 243圖鑑卡各有一次人工條件原生終局；可執行不表示全部技能分支或server等價已驗 |
| 分數 | 有明示假設的條件估分；server gross與積分公式仍Unknown |

已新增[target查詢](docs/boss-target-query.md)，可連查14目標狀態、情境、D(t)與假設。另11個SpecialBoss情境已通過正常CLI輸入檢查，仍為未執行候選，不增加3／14計數。

離線流程直接讀本機配置與已保存原卡，命令列執行凍結原生戰鬥核心，輸出逐回合傷害、技能紀錄及假設。不需要Computer Use、登入遊戲或使用挑戰次數。

## 目前工作

依最新審查#10，11個SpecialBoss候選情境與統一target入口已接通；下一步以週六相關目標優先，驗證原生main與完整coldCP，再更新條件台帳與傷害曲線。新增候選不算已條件模擬。一般Story／legacy與地牢新工作依使用者指示暫緩。

韓當／孫權偷攻複製線已按停損指示結案為已測範圍負結果：第二次偷攻未出現；「完整六卡且王已知傷害高於46893」的新增條件未達，未測部分保留未知。下一條機制由持有卡／敵方覆蓋表選擇，採完整隊對照，先固定成功條件。

## 使用入口

- [完整模型現況與A–H／14目標儀表](docs/full-game-model.md)。
- [魔王CLI、1100與週六1015情境](docs/boss-rotation-offline.md)、[軍團1101入口](docs/guild-boss1101-cli.md)。
- [卡牌／技能／規則／敵方證據查詢](docs/evidence-query.md)、[完整選定技能規格](docs/accepted-readable-query.md)。
- [14目標查詢與11個批次情境](docs/boss-target-query.md)。
- [玩家來源](docs/player-current-input-model.md)、[取得分級](docs/user-card-access.md)、[V6四卡來源機制](docs/vip6-four-card-mechanisms.md)。
- [來源](docs/sources.md)、[規則與未知](docs/rules.md)、[完整驗收契約](docs/full-model-contract.md)。
- [README歷史全文與逐批紀錄](docs/changelog/README-through-20261102.md)、[完整模型歷史全文](docs/changelog/full-game-model-through-20261102.md)。原內容全部搬移保留，歷史數字不作現況覆蓋。

新Begin維持設計；實戰需先固定預測並取得使用者同意。禁止分解／熔煉卡牌、改動／熔煉既有銘文及真金購買。憑證、帳號識別與原始識別媒體不入Git；完整raw及失敗版本保留本機。

---

## docs/full-game-model.md

# 全遊戲模型：目前實作與接續工作

## 完成門檻儀表（2026-11-02）

依[完整模型契約](full-model-contract.md)逐門檻驗收，目前完整通過 **0／8**。下表的「0／1」是該門檻整體尚未驗收；不是把已完成子域當成零進度，也不是工作量百分比。未建立完整測試清單的子域不猜分母。卡、技能列、Prototype族、原生入口、差分案例及實服校準各用自己的計數單位，不相加。

| 門檻 | 整體已過／總數 | 已完成的可核對子域 | 還差什麼才能通過 |
| --- | ---: | --- | --- |
| A：來源與目錄 | 0／1 | 兩份52表已索引；快取477張Card、4333原始Skill列／4332唯一ID；已載Card／Skill選定欄位全量吻合 | 完整引用閉包、非戰鬥／占位分類、跨表及伺服器來源範圍仍須總驗收；原始目錄數不是語義完成數 |
| B/H條件後端／正常CLI | **條件可模擬3／14** | 1101既存正常入口；[1100／1015](boss-rotation-offline.md)各1main＋完整coldCP、D(t)／有限估分／假設與獨立審核；[新增11個情境／target入口](boss-target-query.md)已正常check，僅prepared、不加分 | 新11尚無原生main＋完整coldCP接受；338任意組合與實服合法性未驗，不取代下列正式0／14 |
| D/H今日原王HP量測 | **1個情境／2個來源版本** | [逐API與全部HP寫入](guild-boss1101-primary-hp-measurement.md)的186筆＝385004，main／coldCP與原語義全bytes相同；setup、host通知、commit及終局身分已核 | 限原王正生命／單調扣血範圍；回血、修正、重入、未知writer及其他情境須另驗。不是server gross或整體D／H通過 |
| B焦點：魔王／軍團邪神輸入 | **0／14** | 一般魔王來源0／12、UI軍團邪神0／2；兩配置來源分類及唯讀快取已保存 | 最終敵Card／覆寫／實際回合／特殊卡／召喚需按事前規則對真來源接受；群推廣另0／14，與歷史20分母分開 |
| G焦點：傷害→積分 | **Unknown／未定分母** | 既有魔王對照及[軍團邪神唯一訓練實測](guild-boss-live-training-result.md)：個人+2116／共享淨減144051，與3%文字分列 | 必須實測原傷害、UI／server積分與結算，不能以傷害直接代積分 |
| B：玩家與敵方實例 | 0／1 | [當次338卡](player-current-input-model.md)共同12欄固定profile出生來源綁定（327同輸入沿用＋11新增／CP），原327缺基礎AT／HP欄位不補；338成本原API＋338整份CP全等；同窗Common48B／cost166、8槽、繼續升階UI閾7及111正ID銘文記錄分域；972關／7137個legacy descriptor已回查；一般Story／Difficulty的1104次雙配置來源綁定、FirstBattle真XML及6個GuildInstance接收端已接通；Story0訓練7卡39技能／CP全等；Story1 raw25項事前預測全等，原一步初始化失敗；依原UI入場循環的2次exec／10卡48技能／CP僅作事後校準；Story2原UI循環5exec／13卡61技能／CP已接受；Story3／4各1exec／8卡42技能／整CP已各獨立接受 | **歷史黑箱逐關3／972依使用者指示暫緩；原20來源0／20留存，其中焦點14另列上方。群規則推廣原0／972、0／20及接受群0／25保留歷史，不再安排legacy新工**。原server內部軸0／972、0／20與給定response的client context6／20分列；完整模式覆寫、持有／裝備／布陣合法性未閉合 |
| C：明文與隱藏效果 | 0／1 | 243／243圖鑑Card各有一次原生終局；Python IR為1034 supported原始列；完整可讀規格獨立接受40／55／62／64／95／203／206／207／235／240／334，原包307／快取310個選定SkillID、聯集311；235兩版有限探針＋真正caller／再觸發與source contraction的12項完整獨審通過；[P43來源規格](native-prototype43-powerup-source.md)另覆蓋277列／9形態、61持有實例，1631已有三卡自然觸發，其他分支未齊，不新增完整族 | **完整人類可讀規格審核通過11／125個選定Prototype族**；仍僅限兩份凍結manifest的宣告選定域，其他114族與極端／任意free安全未自動接受；oracle可執行不代替理解 |
| D：基礎流程 | 0／1 | 已有抽牌／等待／入場佇列、死亡／復活／複製、勝負與UI回合映射的指定版本證據 | 尚無覆蓋契約全部流程分支的封閉清單及整體驗收；個別時序回歸保持各自範圍 |
| E：抗性與互動 | 0／1 | 豪氣、異常、神速、物理／法術傷害、治療／吸血、反彈、復活／複製與304／311附加光環已有指定案例 | 每種效果的允許／免疫／bypass／驅散／到期／重入／疊加矩陣未齊；任意initial extra入口仍阻擋 |
| F：隨機與取整 | 0／1 | byte亂數帶、選取分支、部分float32及有號取整鏈已有原生差分 | 初始化隨機與戰鬥亂數來源須完整分開；全部算法的零、負、邊界、大值及分支域尚未封閉 |
| G：實服與持續回歸 | 0／1 | 魔王及地牢已有真來源的有限場面／終局對照，保留事前預測與事後補測之別 | 缺逐事件、跨模式及未參與調整的完整保留驗收；中途切Auto、未實讀回合上限等限制不取消 |
| H：分析輸出 | 0／1 | [機制搜尋契約及HP轉攻回補鏈](boss-mechanism-engines.md)：5精確技能／17條款／9邊、59完整函式及412純來源核對；首自然2條件＋1CP的32項數值通過，具體斷環定位與王傷／HP成長曲線分列。舊比較與幻境來源保留；[偷攻鏈](guild-boss1100-attack-feedback.md)D1成功150、C1／D2未實現，原位置與生存斷點有兩份分域分析及fresh1716核對；[賈詡支援](guild-boss1100-jiaxu-support.md)使D1與一次C1成立，實療636後仍被下一3975半上限費用斷環，D2未發生；王已知9341與完整九筆HP收支均經分離分析；[反制來源圖](guild-boss1100-percent-cost-countermeasures.md)另核共用gate、百分比後層與補師AT連結，未建立原韓當外授保護，停止盲加補師 | **穩定循環接受仍0**；全合法來源池、完整覆蓋與實服校準未齊；來源圖或局部試驗不得升格為最優陣容、勝率或伺服器積分 |

### 14焦點目標的條件可模擬狀態

**條件可模擬3／14；正式輸入閉合0／14**。每個目標只計一個已固定情境，必須正常CLI完整main＋coldCP、曲線／估分／假設與獨立審核通過；XML、草稿、constructor或舊benchmark不加分。[現行機器台帳v2](../models/boss-focus-conditional-ledger-20261102-v2.json)逐欄保留兩版XML、SpecialSex／Card／Force、來源與待驗收分組；[v1歷史原件](../models/boss-focus-conditional-ledger-20261101-v1.json)保留先前缺口。各版本同ID未必同敵人。

| 資源／ID | 原包名稱／快取名稱 | 條件可模擬 | 尚缺的條件輸入／驗收 |
| --- | --- | ---: | --- |
| GuildBossLevelInfo／1100 | 董白 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |
| GuildBossLevelInfo／1101 | 张辽 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |
| SpecialBossLevelInfo／1000 | 魔\*诸葛果  | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1001 | 魔\*王平／魔\*许褚 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1002 | 魔\*花曼 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1003 | 魔\*辛宪英／魔\*陆逊 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1004 | 魔\*法正／魔\*孙坚 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1005 | 魔\*曹植 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1010 | 魔\*诸葛果 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1011 | 魔\*王平／魔\*许褚 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1012 | 魔\*花曼 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1013 | 魔\*辛宪英／魔\*陆逊 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1014 | 魔\*法正／魔\*孙坚 | 0 | 明示假設情境與正常CLI check已通；待原生main＋完整coldCP／獨審，實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1015 | 魔\*曹植 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |

另6個GuildInstance保持獨立，不進14分母。兩新例80上限是情境輸入，不保證UI40；1015是mode7試打標籤，正式mode6未混用。新Begin依#9停在既有設計，沒有實作或新實戰。

B採用[可觀測黑箱終點](native-encounter-blackbox.md)：固定來源／規則對實收最終combat投影逐欄驗證，保留外生RNG／UID等來源；不要求取得server原始碼，也不把回餵response的自洽當來源預測。逐關與群推廣各自計數，原server軸及[20項接收端對照](native-encounter-producer-closure.md)另留。原歷史分母是runtime候選972＋20，現行主分母改為焦點14；原包939＋20及33缺列分開，FirstBattle／19個Vip不加入。25來源語法群仍須數值、缺省及覆寫分支審核後才能經驗性推廣；既有Boss／Story／Rog資料只作training，不回標未見驗收。


## 目前有效範圍：魔王與軍團邪神（使用者2026-11-01 11:55指示）

主線改為魔王（含週六）與UI「軍團邪神」，先閉合最終敵Card、覆寫順序、實際回合上限、特殊卡與召喚，再校準傷害與積分。兩份來源各為12個SpecialBoss＋2個GuildBoss，焦點輸入接受目前 **0／14**；另6個GuildInstance屬不同入口，不因1100／1101同ID混算。UI快取、XML候選及給定response的接收端各有來源，不當成新輸入驗收。

一般Story／legacy的新採集、保留案例、群推廣與地牢新工作依指示暫緩；原逐關 **3／972** 保留，不算失敗。技能優先處理338張持有快照出生技能及焦點敵方會用到的族，連同入場、目標、狀態、抗性與傷害共用機制。338出生向量覆蓋1320技能槽、767個唯一SkillID、102族；加上敵方候選聯集111族，仍不代表當前完整effective技能或合法裝備。

針對持有卡的條件性分析可在量測足夠時開始，輸出傷害、可校準的積分、假設與未驗證範圍；不再等待全部125族／972關。完整A–H仍逐項保留，不能把條件比較升格為全遊戲最佳陣容。積分公式目前Unknown，未猜分母。實戰次數可用，每場先固定預測再開打。見[有效範圍](../models/active-boss-research-scope-20261101-v1.json)。

## 目前排序與機制線止損

依最新審查#10，SpecialBoss 1000–1005、1010–1014的11個明示假設情境已通過正常CLI輸入檢查，[target入口](boss-target-query.md)已接入14目標、10個歷史案例與11個未執行情境。下一步以週六相關目標優先，完成指定情境的原生main與完整coldCP及獨審，再更新3／14分子。新[台帳v2](../models/boss-focus-conditional-ledger-20261102-v2.json)將已準備來源與尚待原生驗收分開，正式0／14、C11／125與A–H0／8不升格。一般關卡與地牢新工作維持暫緩。

韓當／孫權線依指示停止追加救線試驗，已測範圍結案為負結果。已測兩卡7520、賈詡三卡9341，第二次偷攻未出現；法正完整六卡的46893另有原情境，不把兩、三卡結果當成完整隊比較。最新要求的成功條件是「第二次偷攻成立，且完整六卡王已知傷害高於46893」，目前未達；六卡改造未測，不補造勝負，也不回稱先前已事前登記此新條件。見[原三卡結果](guild-boss1100-jiaxu-support.md)與[比例扣血反制邊界](guild-boss1100-percent-cost-countermeasures.md)。下一條機制由[持有／敵方覆蓋表](boss-focus-prototype-coverage.md)選擇，先固定完整隊對照與成功條件。

## 執行與重建

離線後端在隔離AArch64 CPU模擬器內執行凍結客戶端戰鬥程式，直接讀配置與保存的原卡輸入；目前建模與條件模擬不需要Computer Use、登入或挑戰次數。原生可執行不等於已理解全族，亦不代替帳號合法性與實服校準。

各模式指令見下方對應入口；底層native-run環境與原指令完整保留於[歷史執行與重建](changelog/full-game-model-through-20261102.md#執行與重建)。

- [正常魔王CLI與輪替情境](boss-rotation-offline.md)：輸入持有alias，輸出曲線、條件估分與假設。
- [統一證據查詢](evidence-query.md)、[完整選定族查詢](accepted-readable-query.md)、[玩家當次輸入](player-current-input-model.md)。
- [來源](sources.md)、[完整驗收契約](full-model-contract.md)、[實服限定缺口](guild-boss1101-live-gaps.md)。
- [截至2026-11-02的原文件全文與逐批紀錄](changelog/full-game-model-through-20261102.md)、[README歷史全文](changelog/README-through-20261102.md)。歷史數字保留各自日期，不覆蓋此表現況。

新Begin仍停在設計；實戰需先固定預測並經使用者同意。禁止分解／熔煉卡牌、改動／熔煉既有銘文與真金購買；憑證、原始識別媒體及帳號識別不入Git。完整raw、失敗與版本保留本機，每批Git內容不超過2MiB、單evidence不超過256KiB。

---

## docs/boss-target-query.md

# 魔王目標查詢與批次情境

`python -m sanguo.query target <配置ID>` 可查14個焦點目標的來源版本、正式／條件狀態、輸入缺口、情境、傷害曲線、假設與機制案例。這是唯讀資料查詢，不執行戰鬥，也不登入遊戲。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query target 1005
python -m sanguo.query target 1100
```

來源為Google國際版0.43.3／102的兩份凍結配置與原生庫31ee；持有卡與裝備沿用保存的338卡快照。原包與更新快取的manifest嚴格分開，`--manifest`只接受索引宣告的來源；每個案例另列是否適用所選版本，不把快取戰果套到原包。

## 回傳內容

| 欄位 | 意義 |
| --- | --- |
| `identity` | resource、config_id、原名與所選來源版本。 |
| `coverage` | 全域正式0／14、條件3／14與本目標狀態；多隊案例不重複計目標。 |
| `input_gaps` | 帶來源選取位置的具體缺口；正式輸入、條件運算與積分校準分軸。 |
| `cases` | 情境、原持有卡順序、成本、D(t)、假設、條件估分及原執行epoch。完整六卡、兩／三卡片段、來源分析及未執行輸入分開。 |
| `current_entrypoint` | 現行CLI綁定檔路徑與宣告該路徑的service原碼；案例保留自己原先的執行版本。 |
| `current_decision` | 有正式來源的現行研究決策，例如韓當線止損；舊案例的「下一步」保留歷史時點。 |

已聯結10個歷史案例，包含1100原六卡／法正／偷攻兩卡／賈詡三卡／反制來源分析、1101訓練基準與三個主線比較，以及1015六卡。D(t)與數值直接選取原檔；CSV僅做明示欄位適配，不重算傷害。已知王量維持原`settled_candidate`範圍，server gross與分數仍Unknown。

## 11個新增情境

SpecialBoss 1000–1005、1010–1014已按同一產生流程建立明示假設情境，並通過正常CLI輸入檢查。它們在查詢中為`prepared_not_executed`，D(t)、已知王量與估分為`null`並附原因。**條件可模擬計數仍3／14**，原生main＋完整coldCP及獨審完成後才另行更新。

```powershell
python -m sanguo.guild_boss check --scenario models/boss-rotation-special1005-scenario-20261102-v2.json
```

1005沿原配置保留三卡：592等級120、1等級200、136等級200／四星。1003／1013原敵向量為`[68,597]`，主王索引為1；1010主王為583，圖示582不作身分來源。向量索引、實際場上position與原王物件身分各自保存。動態召喚由原引擎執行，沒有把計分用SpecialCard列表預插到敵方初始隊伍。

Card14未觀測欄位、BP／策略gate、XML baseHP選作合成response值、有限RNG、時鐘、Auto與回合輸入均保留逐組歸因。合成response值不表示現在伺服器共享HP；輸入中的80 native turn是明示上限，不保證打滿UI40。新情境的來源覆寫及實服合法性仍未驗。

## 來源層與重現

[target binding](../models/boss-target-query-binding-20261102-v1.json)精確綁定provider、索引及原ApplicationQuery契約；[target index](../models/boss-target-query-index-20261102-v1.json)聯結正式原檔，[台帳v2](../models/boss-focus-conditional-ledger-20261102-v2.json)保留舊版與14列原來源，只更新11個已準備欄位及待驗收分組。舊C10台帳文字明標歷史，現況C11的來源另列。正式data catalog仍有18＋11項Unknown規則，沒有因索引建好而升格。

正常戰鬥入口使用[boss-v7](../models/boss-rotation-cli-binding-v7.json)，保留舊140個來源路徑與舊1100／1015兩個來源epoch。v5／v6及既有案例原件保留，舊三個完整請求與五類原查詢答案已逐值對照。新綁定若有任一來源雜湊改變會拒絕，不跳過守門；原始大型結果、失敗版本及本機保存索引各留其原時點。

本批只完成來源、程式與輸入檢查，沒有新增native對局或實戰。執行方式見[離線CLI](boss-rotation-offline.md)，實服限定缺口見[校準邊界](guild-boss1101-live-gaps.md)。

---

## data/README.md

# 遊戲資料與查詢來源

`data/`保存正式的版本化sources、entities、claims、rules與observations catalog；目前已有來源、數值及觀測，不是全遊戲機制的完整資料庫。所有JSON仍使用schema_version=1.0的catalog格式，規格見[資料模型](../docs/data-model.md)。新領域的型別資料不直接混入此loader的遞迴範圍。

現行來源依用途分層：

- `data/`：正式欄位斷言與觀測。正式規則共29項，來自`rules/core.json`的18項及`rules/dungeon-20261030.json`的11項；目前仍全為Unknown／null。空catalog代表該正式槽未蒐集，不代表遊戲沒有該系統。
- `evidence/`：原始配置、manifest、可公開觀測、小型審核與保存索引。完整本機raw的位置由索引記錄，hash供核對，不代替原件保存。
- `models/`：綁定原來源的規格、情境、接受台帳、機制案例與版本化查詢binding。`native_confirmed`、完整可讀選定族、條件可模擬與正式Verified是不同軸；各項範圍回讀其精確manifest及來源，不因收進models就升格。
- `src/sanguo/query.py`：唯讀聯結入口。card／skill／rule等查詢及新增的`target <configID>`各回傳來源版本、未知與適用範圍。見[target說明](../docs/boss-target-query.md)、[魔王儀表](../docs/full-game-model.md)與[條件台帳v2](../models/boss-focus-conditional-ledger-20261102-v2.json)；11個prepared情境仍未執行，不增加條件分子。
- `docs/`：人讀導航與解釋，不能代替原始證據或把未驗證假設改成遊戲規則。

當前魔王焦點採正式輸入0／14與條件可模擬3／14分域。D(t)、假設與已跑案例各自保留輸入及來源epoch；尚未執行的完整情境不增加條件分子，已跑多隊也不重複計同一target。server gross與積分公式尚未閉合。

後續新增資料仍須記錄來源、取得日期、平台／版本與驗證範圍，分開使用者提供、已確認、假設與未知。原始觀測與整理後資料分開，不覆蓋歷史；不提交個資、帳號識別或大型媒體。`templates/`只是錄入範本；SQLite等查詢快取可再生，來源JSON及其精確binding才是版本依據。
