# 全遊戲模型：目前實作與接續工作

## 完成門檻儀表（2026-11-02）

依[完整模型契約](full-model-contract.md)逐門檻驗收，目前完整通過 **0／8**。下表的「0／1」是該門檻整體尚未驗收；不是把已完成子域當成零進度，也不是工作量百分比。未建立完整測試清單的子域不猜分母。卡、技能列、Prototype族、原生入口、差分案例及實服校準各用自己的計數單位，不相加。

| 門檻 | 整體已過／總數 | 已完成的可核對子域 | 還差什麼才能通過 |
| --- | ---: | --- | --- |
| A：來源與目錄 | 0／1 | 兩份52表已索引；快取477張Card、4333原始Skill列／4332唯一ID；已載Card／Skill選定欄位全量吻合 | 完整引用閉包、非戰鬥／占位分類、跨表及伺服器來源範圍仍須總驗收；原始目錄數不是語義完成數 |
| B/H條件後端／正常CLI | **條件可模擬14／14** | 原1100／1101／1015與[新11場](boss-target-native-results.md)皆正常CLI main＋完整coldCP、D(t)／條件估分／假設及獨審；[查詢](boss-target-query.md)保原21案例並追加11個已接受基準 | 每target僅一個凍結情境；338任意組合、完整技能分支與實服合法性未驗，不取代下列正式0／14 |
| D/H今日原王HP量測 | **1個情境／2個來源版本** | [逐API與全部HP寫入](guild-boss1101-primary-hp-measurement.md)的186筆＝385004，main／coldCP與原語義全bytes相同；setup、host通知、commit及終局身分已核 | 限原王正生命／單調扣血範圍；回血、修正、重入、未知writer及其他情境須另驗。不是server gross或整體D／H通過 |
| D/H既有基準終局診斷 | **14／14指定基準** | [終局與傷害窗口](boss-baseline-bottlenecks.md)只讀原raw及獨審：11牆0、1全空、2timeout；71跨零中12後續正HP；原王候選與最高三回合分列 | 只接受索引指定14個舊基準；不是任意隊驗證或14個正式輸入。queued最後牆傷SkillID未知，HP跨零不等於最終死亡 |
| B焦點：魔王／軍團邪神輸入 | **0／14** | 一般魔王來源0／12、UI軍團邪神0／2；兩配置來源分類及唯讀快取已保存 | 最終敵Card／覆寫／實際回合／特殊卡／召喚需按事前規則對真來源接受；群推廣另0／14，與歷史20分母分開 |
| G焦點：傷害→積分 | **Unknown／未定分母** | 既有魔王對照及[軍團邪神唯一訓練實測](guild-boss-live-training-result.md)：個人+2116／共享淨減144051，與3%文字分列 | 必須實測原傷害、UI／server積分與結算，不能以傷害直接代積分 |
| B：玩家與敵方實例 | 0／1 | [當次338卡](player-current-input-model.md)共同12欄固定profile出生來源綁定（327同輸入沿用＋11新增／CP），原327缺基礎AT／HP欄位不補；338成本原API＋338整份CP全等；同窗Common48B／cost166、8槽、繼續升階UI閾7及111正ID銘文記錄分域；972關／7137個legacy descriptor已回查；一般Story／Difficulty的1104次雙配置來源綁定、FirstBattle真XML及6個GuildInstance接收端已接通；Story0訓練7卡39技能／CP全等；Story1 raw25項事前預測全等，原一步初始化失敗；依原UI入場循環的2次exec／10卡48技能／CP僅作事後校準；Story2原UI循環5exec／13卡61技能／CP已接受；Story3／4各1exec／8卡42技能／整CP已各獨立接受 | **歷史黑箱逐關3／972依使用者指示暫緩；原20來源0／20留存，其中焦點14另列上方。群規則推廣原0／972、0／20及接受群0／25保留歷史，不再安排legacy新工**。原server內部軸0／972、0／20與給定response的client context6／20分列；完整模式覆寫、持有／裝備／布陣合法性未閉合 |
| C：明文與隱藏效果 | 0／1 | 243／243圖鑑Card各有一次原生終局；Python IR為1034 supported原始列；完整可讀規格獨立接受40／55／62／64／95／203／206／207／235／240／334，原包307／快取310個選定SkillID、聯集311；235兩版有限探針＋真正caller／再觸發與source contraction的12項完整獨審通過；[P43雙版有界結果](native-prototype43-bounded-results.md)各完成277定義建構／刪除、58 API、自然終局及完整coldCP，另12個500／501／502條件補充main／整CP；完整277列／9形態與61持有實例來源保留，大值數值及全族聯審未齊，不新增完整族 | **完整人類可讀規格審核通過11／125個選定Prototype族**；仍僅限兩份凍結manifest的宣告選定域，其他114族與極端／任意free安全未自動接受；oracle可執行不代替理解 |
| D：基礎流程 | 0／1 | 已有抽牌／等待／入場佇列、死亡／復活／複製、勝負與UI回合映射的指定版本證據 | 尚無覆蓋契約全部流程分支的封閉清單及整體驗收；個別時序回歸保持各自範圍 |
| E：抗性與互動 | 0／1 | 豪氣、異常、神速、物理／法術傷害、治療／吸血、反彈、復活／複製與304／311附加光環已有指定案例 | 每種效果的允許／免疫／bypass／驅散／到期／重入／疊加矩陣未齊；任意initial extra入口仍阻擋 |
| F：隨機與取整 | 0／1 | byte亂數帶、選取分支、部分float32及有號取整鏈已有原生差分 | 初始化隨機與戰鬥亂數來源須完整分開；全部算法的零、負、邊界、大值及分支域尚未封閉 |
| G：實服與持續回歸 | 0／1 | 魔王及地牢已有真來源的有限場面／終局對照，保留事前預測與事後補測之別 | 缺逐事件、跨模式及未參與調整的完整保留驗收；中途切Auto、未實讀回合上限等限制不取消 |
| H：分析輸出 | 0／1 | [機制搜尋契約及HP轉攻回補鏈](boss-mechanism-engines.md)：5精確技能／17條款／9邊、59完整函式及412純來源核對；首自然2條件＋1CP的32項數值通過，具體斷環定位與王傷／HP成長曲線分列。舊比較與幻境來源保留；[偷攻鏈](guild-boss1100-attack-feedback.md)D1成功150、C1／D2未實現，原位置與生存斷點有兩份分域分析及fresh1716核對；[賈詡支援](guild-boss1100-jiaxu-support.md)使D1與一次C1成立，實療636後仍被下一3975半上限費用斷環，D2未發生；王已知9341與完整九筆HP收支均經分離分析；[反制來源圖](guild-boss1100-percent-cost-countermeasures.md)另核共用gate、百分比後層與補師AT連結，未建立原韓當外授保護，停止盲加補師；[1005完整六卡加攻／借攻](saturday1005-growth-export.md)新增A／B1兩場及各完整coldCP，原王候選866／3266，成長後無後繼借攻，機制與性能條件皆負；未知donor／queued歸因未升格 | **穩定循環接受仍0**；全合法來源池、完整覆蓋與實服校準未齊；來源圖或局部試驗不得升格為最優陣容、勝率或伺服器積分 |

**H新增：**[持有卡陣容搜尋](lineup-search.md)對1101／1100／1015各完成多隨機帶比較，首名皆過正常main＋CP；仍是條件比較，不改任何門檻計數。

### 14焦點目標的條件可模擬狀態

**條件可模擬14／14；正式輸入閉合0／14**。每個目標只計一個已固定情境，必須正常CLI完整main＋coldCP、曲線／估分／假設與獨立審核通過；XML、草稿、constructor或舊benchmark不加分。[現行機器台帳v3](../models/boss-focus-conditional-ledger-20261102-v3.json)逐欄保留兩版XML、SpecialSex／Card／Force、來源與待驗收分組；[v1歷史原件](../models/boss-focus-conditional-ledger-20261101-v1.json)保留先前缺口。各版本同ID未必同敵人。

| 資源／ID | 原包名稱／快取名稱 | 條件可模擬 | 尚缺的條件輸入／驗收 |
| --- | --- | ---: | --- |
| GuildBossLevelInfo／1100 | 董白 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |
| GuildBossLevelInfo／1101 | 张辽 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |
| SpecialBossLevelInfo／1000 | 魔\*诸葛果  | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1001 | 魔\*王平／魔\*许褚 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1002 | 魔\*花曼 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1003 | 魔\*辛宪英／魔\*陆逊 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1004 | 魔\*法正／魔\*孙坚 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1005 | 魔\*曹植 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1010 | 魔\*诸葛果 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1011 | 魔\*王平／魔\*许褚 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1012 | 魔\*花曼 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1013 | 魔\*辛宪英／魔\*陆逊 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1014 | 魔\*法正／魔\*孙坚 | 1 | 指定快取六卡main／完整coldCP及獨審已過；實服覆寫與積分未校準 |
| SpecialBossLevelInfo／1015 | 魔\*曹植 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |

另6個GuildInstance保持獨立，不進14分母。80上限是情境輸入，不保證UI40；1015是mode7試打標籤，正式mode6未混用。新Begin依#9停在既有設計，沒有實作或新實戰。

B採用[可觀測黑箱終點](native-encounter-blackbox.md)：固定來源／規則對實收最終combat投影逐欄驗證，保留外生RNG／UID等來源；不要求取得server原始碼，也不把回餵response的自洽當來源預測。逐關與群推廣各自計數，原server軸及[20項接收端對照](native-encounter-producer-closure.md)另留。原歷史分母是runtime候選972＋20，現行主分母改為焦點14；原包939＋20及33缺列分開，FirstBattle／19個Vip不加入。25來源語法群仍須數值、缺省及覆寫分支審核後才能經驗性推廣；既有Boss／Story／Rog資料只作training，不回標未見驗收。


## 目前有效範圍：魔王與軍團邪神（使用者2026-11-01 11:55指示）

主線改為魔王（含週六）與UI「軍團邪神」，先閉合最終敵Card、覆寫順序、實際回合上限、特殊卡與召喚，再校準傷害與積分。兩份來源各為12個SpecialBoss＋2個GuildBoss，焦點輸入接受目前 **0／14**；另6個GuildInstance屬不同入口，不因1100／1101同ID混算。UI快取、XML候選及給定response的接收端各有來源，不當成新輸入驗收。

一般Story／legacy的新採集、保留案例、群推廣與地牢新工作依指示暫緩；原逐關 **3／972** 保留，不算失敗。技能優先處理338張持有快照出生技能及焦點敵方會用到的族，連同入場、目標、狀態、抗性與傷害共用機制。338出生向量覆蓋1320技能槽、767個唯一SkillID、102族；加上敵方候選聯集111族，仍不代表當前完整effective技能或合法裝備。

針對持有卡的條件性分析可在量測足夠時開始，輸出傷害、可校準的積分、假設與未驗證範圍；不再等待全部125族／972關。完整A–H仍逐項保留，不能把條件比較升格為全遊戲最佳陣容。積分公式目前Unknown，未猜分母。實戰次數可用，每場先固定預測再開打。見[有效範圍](../models/active-boss-research-scope-20261101-v1.json)。

## 目前排序與機制線止損

最新審查#11：C43已完成雙版008與009有界對照，但真Card567＋1268產生F32 2.5B後的FCVTZS／FPCR及完整十二項聯審仍Unknown，C11不升；本批不再開C43 native epoch。接續按持有覆蓋平行整理P61／P346／P250的人讀來源規格，只對來源無法確定的分支安排必要原生差分。P97完整來源與路由候選封存，1005負線不重啟。[14份既有基準終局](boss-baseline-bottlenecks.md)已完成只讀原raw與獨審：11牆歸零、1100全空、1000／1010到UI40，71跨零中12後續正HP；confirmed敵Skill限同方法／frame交易，最終queued牆來源Unknown。全部回合候選總額與最高三回合分列，原王／護衛／同ID召喚不混。下一機制對應這些瓶頸；[14目標實戰缺口](boss-target-live-gaps.md)已收為一頁，Begin維持設計，不開新實戰。

截至審查#10，SpecialBoss 1000–1005、1010–1014的11個情境各完成1main＋完整coldCP、根純重算與獨審；[逐王結果](boss-target-native-results.md)及[target入口](boss-target-query.md)先接回32個案例，其中原21案逐欄保留、新11案皆執行v7；另兩個機制案例透過獨立registry追加，現行共34案，原32逐欄不變。現行[台帳v3](../models/boss-focus-conditional-ledger-20261102-v3.json)條件14／14，正式0／14、C11／125與A–H0／8不變。接續的[1005整隊加攻／借攻對照](saturday1005-growth-export.md)已完成A／B1各main＋完整coldCP與獨審。A雖五卡各增480，卻晚於甄姬最後一次借攻；A866、B1為3266、歷史B0為8653且未重跑，M1／M1_primary／M2及兩項提升條件皆負。本線停止追加救線，取得的完整隊負結果接入統一target查詢；一般關卡與地牢新工作維持暫緩。

韓當／孫權線依指示停止追加救線試驗，已測範圍結案為負結果。已測兩卡7520、賈詡三卡9341，第二次偷攻未出現；法正完整六卡的46893另有原情境，不把兩、三卡結果當成完整隊比較。最新要求的成功條件是「第二次偷攻成立，且完整六卡王已知傷害高於46893」，目前未達；六卡改造未測，不補造勝負，也不回稱先前已事前登記此新條件。見[原三卡結果](guild-boss1100-jiaxu-support.md)與[比例扣血反制邊界](guild-boss1100-percent-cost-countermeasures.md)。下一條機制由[持有／敵方覆蓋表](boss-focus-prototype-coverage.md)選擇，先固定完整隊對照與成功條件。

## 執行與重建

離線後端在隔離AArch64 CPU模擬器內執行凍結客戶端戰鬥程式，直接讀配置與保存的原卡輸入；目前建模與條件模擬不需要Computer Use、登入或挑戰次數。原生可執行不等於已理解全族，亦不代替帳號合法性與實服校準。

各模式指令見下方對應入口；底層native-run環境與原指令完整保留於[歷史執行與重建](changelog/full-game-model-through-20261102.md#執行與重建)。

- [正常魔王CLI與輪替情境](boss-rotation-offline.md)：輸入持有alias，輸出曲線、條件估分與假設。
- [統一證據查詢](evidence-query.md)、[完整選定族查詢](accepted-readable-query.md)、[玩家當次輸入](player-current-input-model.md)。
- [來源](sources.md)、[完整驗收契約](full-model-contract.md)、[實服限定缺口](guild-boss1101-live-gaps.md)。
- [截至2026-11-02的原文件全文與逐批紀錄](changelog/full-game-model-through-20261102.md)、[README歷史全文](changelog/README-through-20261102.md)。歷史數字保留各自日期，不覆蓋此表現況。

新Begin仍停在設計；實戰需先固定預測並經使用者同意。禁止分解／熔煉卡牌、改動／熔煉既有銘文與真金購買；憑證、原始識別媒體及帳號識別不入Git。完整raw、失敗與版本保留本機，每批Git內容不超過2MiB、單evidence不超過256KiB。

準備階段3d7106的README／儀表／target說明／資料分層全文保留於[前階段現況快照](changelog/boss-target-v7-state-20261102.md)。


## 治療與攻擊吸血的來源模型（2026-11-02）

[P61](prototype61-source-reviewed.md)與[P250](prototype250-source-reviewed.md)已完整列出兩配置79／81與65／66個定義、46／29持有實例的來源範圍、觸發／目標／逐步F32／W32、到期／重設及互動，並通過獨立語義審核。P61既有207個API request與來源公式吻合；原writer有限格另精確重用，沒有冒成新native或p5 cap-binding。P250是攻擊回呼返回量的FIFO回補，滿血者仍占群療分母；不是受傷回血或所有傷害皆吸血。

[來源接受層](../models/health-source-semantics-adoption-20261102-v1.json)與完整族C分子分開：P61仍缺request數值邊界／cap觀測或可接受縮約，P250數值極端／具體生命週期域也未全驗；來源已決不新增VM，C11、正式0／14、條件14／14及A–H0／8不變。P346的19組selected child契約補寫中，未以一行索引代完整效果規格。
