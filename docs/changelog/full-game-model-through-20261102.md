# 完整模型文件歷史全文（截至2026-11-02）

此處搬移提交 `a2d275197ed73b70facb7954c07d3b233f197bad` 的原文件全文；只調整相對連結以維持原目標，未刪除原段落、數字或歷史判定。以下內容表示各原紀錄時點，現況見[完整模型儀表](../full-game-model.md)。重跑命令仍以專案根目錄為工作目錄。

---

# 全遊戲模型：目前實作與接續工作

2026-11-02新增[半上限扣血反制的來源模型](../guild-boss1100-percent-cost-countermeasures.md)：已核同一持續有效禁法、phase或穩定空對位不能只停7025而保留7024；選定百分比直進BASE，不經普通／魔法專用防護。P340等自身保護與原韓當的外授路徑分開；賈詡2053讀補師攻擊，韓當偷攻不直接增加該治療。這批收斂下一個機制問題，沒有新反制對局，不宣稱所有反制皆不可能；完整C11／125、條件3／14、正式0／14及A–H0／8不升格。

2026-11-02已完成[賈詡支援的三卡固定對照](../guild-boss1100-jiaxu-support.md)：原韓當／孫權加入持有賈詡，成本64、261exec／UI10、王本體已知扣血9341，main與完整coldCP整份gzip相同。入場增加1400生命上限與當前生命、首次實療636，讓韓當通過原1250致死窗口，首次實現王儲存攻擊1350→1511的複製；下一筆半上限3975仍使韓當離場，沒有第二次偷攻。九筆生命寫入已逐筆閉合，這是整卡／裝備／時序條件對照，尚非穩定循環或單技能收益。[P43人讀來源表](../native-prototype43-powerup-source.md)覆蓋277列／9種參數形態、持有61實例；仍有未測分支，完整族接受維持C11／125。條件可模擬3／14、正式0／14及A–H0／8不變；85–93分僅無加成100傷1分假說，server積分未知。全程離線，沒有登入、ADB、Computer Use或新實戰。

2026-11-01已完成[韓當／孫權攻擊資源鏈的固定啟動實驗](../guild-boss1100-attack-feedback.md)：成本43、194exec／UI9、王已知7520，main＋完整coldCP整份gzip相同。真正2971偷150成立，但反彈後韓當僅剩264HP，後續1250魔法分派使其離場，沒有王複攻或再偷攻；最外Strategy1只保來源支持歸因。卡內position與field容器index分開，未hook中間值不補猜。作者與審者曾混用分析目錄，已保原並撤回錯稱的獨審1336；隔離後fresh直接獨審1716項通過、非盲審且明示曝光，沒有重跑戰鬥。[機讀案例](../../models/guild-boss1100-attack-feedback-mechanism-case-20261101-v1.json)保留D1／C1／D2與每個斷點。條件3／14、正式0／14、C11／125與A–H0／8不變，分數72–75僅無加成100假說，server未知。全程無登入／ADB／Computer Use／實戰／既有裝備或真金改動。

2026-11-01機制批：已接受[懼魔P235的完整選定規格](../native-prototype235-magic-vulnerability.md)，兩版4／5個精確定義、12項完整語義獨審；**C11／125**，原包307／快取310、跨版聯集311個可查SkillID。共用查詢改為readable-v10／immutable-v11 delta／玩家輸入v6，正常魔王CLI來源為boss-v6；舊C10／v5等結果保留各自歷史時期。另以[六卡王越換法正](../guild-boss1100-fazheng-mechanism-chain.md)檢查魔傷增幅→自發群療：王體已知34347→46893、成本123→121，各main＋完整coldCP一致；UI7首次群補全溢出，孫尚香此前已被反死，沒有形成永動。屬整卡／裝備／時序的條件對照，不是單技能收益或最佳隊。**條件可模擬3／14、正式輸入0／14、A–H0／8**不變，server gross／積分仍Unknown；無登入、ADB、Computer Use、新實戰或帳號改動。

2026-11-01輪替批已把[軍團董白1100與週六曹植1015](../boss-rotation-offline.md)接入同一離線CLI，各1main＋完整coldCP、gzip全bytes相同：373exec／UI12／王已知34347，447exec／UI13／王已知8082。**條件可模擬3／14，正式輸入接受仍0／14**；server分數未校準，兩例只用明示無加成100傷1分假說。全程不登入、不啟動Android模擬器、不使用Computer Use或挑戰次數。[338持有與焦點111族覆蓋表](../boss-focus-prototype-coverage.md)區分完整C10與selected條款；下一族選P235，原始大raw留本機，Git採每批2MiB上限。

本批推進D／H的[原王傷害計量](../guild-boss1101-primary-hp-measurement.md)：1個固定六卡情境、2個Python來源版本、2main＋2coldCP，186筆來源合格扣血＝385004；所有舊語義gzip全等，初始化500M→T不入傷害。原王正生命範圍的量測已有[有限接受](../../models/guild-boss1101-primary-hp-acceptance-20261101-v1.json)，其他情境與server gross／積分不繼承。v4b正常check／run及報表入口已接通；source-v4完整窄審、v4b147項、actual3290＋66增量與40個完整native aliases分域保存。C10／125、焦點0／14及A–H0／8不升。新Begin依#9停在既有設計，不新增入口實作；不把來源設計當實服入口完成。

本批推進D／E的具體調度與H的機制歸因：[三隊5830項原raw核對與97項窄審](../guild-boss1101-mainline-mechanisms.md)將未上場組件與真正觸發分開；[155的330／331選定規格](../guild-boss1101-card155-absorb.md)有12條源規則、兩種真caller及176項獨立窄查，沒有升完整族。[NoSlow新整隊](../guild-boss1101-no-slow.md)只有slot4王越190→夏侯霸206，手牌抵抗端點吻合、補第五場位但已知王傷少34800；source85／actual1591及root原始首query核回，main＋coldCP各2204exec/UI40完整保存相同。核心原碼與舊raw未改；C10／125、焦點0／14及A–H0／8不升。下一個輸入閉合工作已定位[新Begin三個介面缺口](../guild-boss1101-live-begin-readiness.md)，尚未實作／實戰；該時點完整HP寫入與host-write覆蓋仍待獨立profile驗證；目前已由頁首所述的有限量測閉合指定情境，仍不稱server gross。

最新批次直接推進H的條件配隊比較與今日1101可用入口：[多卡／估分修正](../guild-boss1101-lineup-and-score.md)通過正常53項測試、獨立來源1117核及成本166六卡main＋CP；[三方向機制案例](../guild-boss1101-mainline-comparison.md)各達UI40，原王已知候選370558／385004／379810，同成本替換版UI33超過前期方案。這是固定輸入、固定tape下的條件曲線，不是H整體、最佳配隊、完整gross或實服積分驗收。完整A–H0／8、C10／125、焦點輸入0／14不升；972依使用者指示暫緩。新工作不再另開不影響這條比較的小差分。真正server缺口與所需最多2次試驗見[一頁提案](../guild-boss1101-live-gaps.md)，本批0新增實戰與Computer Use。

2026-11-01已接受[共享HP的schema2離線入口](../guild-boss1101-T-parameters.md)1／1：只改明示T與獨立歸因；兩個預先固定假設131274920／131274919，各main＋coldCP共4終局，首次reset精確保留1HP差、各324exec／UI12，王已知候選均4498，末T131270422／131270421。Control142／odd141獨立核對，1417個完整差異逐項有源歸因、0未解。原v1六模型／接受／raw不回寫，新binding保原75個外部來源；0只是明示輸入邊界，未驗自然終局，全部T／338／14關與gross／server公式仍未閉合。

2026-11-01已補[完整死亡派發對照](../guild-boss1101-death-dispatch.md)：三組×兩cold共6片段，310步／2372事件、獨立507核過。我方Card62死亡讓王7026攻擊1000→11000；護衛死亡則王active0仍queued／exec且AT保持1000，同時我方呂布25／1721合法加200至5470。同Player指戰鬥同邊，與魏蜀吳群國別分開。原API批D06 Unknown保留，新證據只接受選定條款；完整C10／125、焦點0／14與A–H0／8不變。[免反擊來源候選](../guild-boss1101-counter-source.md)另排出三個目前未持有且不可取得的直接卡源，factory／reset／實際抑制仍未驗，不當成持有卡方案。

2026-11-01已保存[今日邪神API差分](../guild-boss1101-api-differentials.md)：10個原API變體＋1control，159步／585事件，7個選定端點吻合、3個Unknown，1037獨立核對。舊training另見五次噬魂各加10000儲存攻擊、11次按當前攻擊一半的反擊，以及緩步wait+5；我方召喚物死亡也可餵王加攻。這些是D／E／F的有界觀測，不是九技完整分支或新實服驗收。[計分來源](../guild-boss1101-score-producer.md)另有23完整函式、357獨立來源核對：F32逐次加成helper已讀懂，真正caller與server公式仍Unknown。今日CLI及後端各1／1，焦點0／14、C10／125與A–H0／8不變。

**正式離線CLI已接受1／1。** [一條指令](../guild-boss1101-cli.md)可輸入338持有alias與完整情境，輸出原始main／CP、王傷已知候選曲線、條件估分與假設；條件隊伍／記錄重播兩profile各2終局與原正式raw逐byte相同，11正常測試、84來源與350＋49實際核對通過。範圍仍今日1101／固定tuple／已凍來源，不是全338陣容、14敵方或實服完成；gross／server積分Unknown。

**可換持有輸入分支已完成一套兩卡原生驗證。** [兩卡格式案例](../guild-boss1101-conditional-input.md)使用7張初始卡與原Auto、各324exec／完整CP，590項獨立核對；step23為5／2／2，沒有舊停點硬鎖。UI12牆0時109仍HP380，王體battle-net4498；完整gross／server分數仍Unknown。今日條件後端另計1／1，當時正式CLI0／1（後由上方正式入口閉合）、焦點0／14、C10／125、A–H0／8保持。

**今日1101離線基準已完成main1＋wholeCP1。** [完整結果](../guild-boss1101-native-baseline.md)各778exec、首次step23投影相等、終局UI16、王體battle-net144051，422項獨立raw／來源核對通過。新observer每場3297、內建每場911，Gate兩場合8416；曲線與護衛221分攤53498等來源分列，gross／server積分仍Unknown。[九技人讀規格](../guild-boss1101-mechanisms.md)55條＋共用排程14條、183完整源及119函式已有1519獨立來源核對。這批推進D／E／F／G訓練觀測與H度量子域；該批原CLI0／1已由上方正式入口閉合，焦點0／14、C10／125及A–H0／8保持。

**今日軍團邪神1101張遼先做。** 四卡tailcall同輸入重播已收尾，HP循環線暫停、不再新epoch。[唯一實測與既存原生對照](../guild-boss-live-training-result.md)已提升：個人+2116分、共享HP淨減144051，244／14361既存核對完整保存；共享淨差不當gross、server積分仍Unknown。接著九技人讀規格／差分及338持有離線CLI。**此段當時可換輸入CLI接受0／1，後由上方正式入口閉合**，單例重建不冒成CLI。新ADB[頁面補證](../../evidence/guild-boss1101-adb-readonly-observation-20261101.json)記錄40回合與蜀／群每張3%積分文字；使用者已重新授權登入，改走ADB及原生離線資料，不新增挑戰。正式焦點0／14、C10／125、A–H0／8保持。見[有效排序v4](../../models/active-research-priority-20261101-v4.json)。

更新：2026-11-02（Asia/Taipei）。原始目標是完整戰鬥與卡牌模型；2026-11-01 11:55後依下述魔王焦點與條件分析範圍推進；工作由代理持續推進及審核，不需要使用者逐項操作或驗收。**目前已接通原生客戶端戰鬥核心及全部圖鑑卡的運算；關卡輸入、合法性與實服校準仍有缺口，尚未宣稱全遊戲建模結束。**

使用者最新指定以**王本體總傷害最大化**為目標，研究單位改成可自我維持／累積／放大的機制鏈，並比較長戰成長、生存／輸出邊界及短戰爆發的逐回合曲線。既有固定條件比較保留，停止以擴大排列窮舉作主線。[搜尋契約](../../models/boss-mechanism-search-contract-20261101-v1.json)與[第一條HP轉攻回補候選](../boss-mechanism-engines.md)列明啟動、每圈淨收支、重設、上限與反例。此句原時點曾限定只做離線；後續使用者已重新允許登入，改走ADB唯讀與離線原生主線，新增挑戰仍待另行同意，原限制保留在v2歷史。

最新[取得分級](../user-card-access.md)已建立13張具名稀有卡、按真圖鑑順序的32項不可取得區間及V6條件例外。已有諸葛果155／龐德157與追加取得難度分域；使用者後續已確認第三魏卡為程昱166，現行四卡為朱然163／郝昭168／程昱166／張溫173，先前null留在v1。原65／69／79／154快取差集與評級只保其歷史用途，未作本次V6收益結論。取得層與戰鬥可用性／合法性分開。

該分級現已由[純查詢介面](../../src/sanguo/user_card_access.py)提供給分析器，嚴格重核六份正式資料。v2因程昱166確認新增一項測試，19項正式測試、fresh八答案與四次CLI通過；v1原18項分期保留。已持有實例、追加養成與原技能生成物分域，70仍待確認，172不因舊提問成可得卡；不修改Query10舊綁定或原生效果，不升整體門檻。

機制搜尋已完成[第一個自然啟動案例](../hp-engine-first-natural-test.md)：2主條件＋1完整CP，536個exec、860事件，32／32觀測數值與事前預測吻合、獨立1680項核過。夏侯涓UI6先離場，899／3389吸血群療UI7才啟動；三卡的推拿898與直接HP200另列，仍未形成回補閉環。兩組王本體觀測低階實扣1850、正HP成長1400、淨450，不把淨值冒為傷害。小型完整原生gzip／分析來源均已保存；精確實耗Unknown、無新遊戲操作。整族10／125、焦點0／14與A–H0／8不升。
## 目前有效範圍：魔王與軍團邪神（使用者2026-11-01 11:55指示）

主線改為魔王（含週六）與UI「軍團邪神」，先閉合最終敵Card、覆寫順序、實際回合上限、特殊卡與召喚，再校準傷害與積分。兩份來源各為12個SpecialBoss＋2個GuildBoss，焦點輸入接受目前 **0／14**；另6個GuildInstance屬不同入口，不因1100／1101同ID混算。UI快取、XML候選及給定response的接收端各有來源，不當成新輸入驗收。

一般Story／legacy的新採集、保留案例、群推廣與地牢新工作依指示暫緩；原逐關 **3／972** 保留，不算失敗。技能優先處理338張持有快照出生技能及焦點敵方會用到的族，連同入場、目標、狀態、抗性與傷害共用機制。338出生向量覆蓋1320技能槽、767個唯一SkillID、102族；加上敵方候選聯集111族，仍不代表當前完整effective技能或合法裝備。

針對持有卡的條件性分析可在量測足夠時開始，輸出傷害、可校準的積分、假設與未驗證範圍；不再等待全部125族／972關。完整A–H仍逐項保留，不能把條件比較升格為全遊戲最佳陣容。積分公式目前Unknown，未猜分母。實戰次數可用，每場先固定預測再開打。見[有效範圍](../../models/active-boss-research-scope-20261101-v1.json)。

## 完成門檻儀表（2026-11-02）

依[完整模型契約](../full-model-contract.md)逐門檻驗收，目前完整通過 **0／8**。下表的「0／1」是該門檻整體尚未驗收；不是把已完成子域當成零進度，也不是工作量百分比。未建立完整測試清單的子域不猜分母。卡、技能列、Prototype族、原生入口、差分案例及實服校準各用自己的計數單位，不相加。

| 門檻 | 整體已過／總數 | 已完成的可核對子域 | 還差什麼才能通過 |
| --- | ---: | --- | --- |
| A：來源與目錄 | 0／1 | 兩份52表已索引；快取477張Card、4333原始Skill列／4332唯一ID；已載Card／Skill選定欄位全量吻合 | 完整引用閉包、非戰鬥／占位分類、跨表及伺服器來源範圍仍須總驗收；原始目錄數不是語義完成數 |
| B/H條件後端／正常CLI | **條件可模擬3／14** | 1101既存正常入口；[1100／1015](../boss-rotation-offline.md)各1main＋完整coldCP、D(t)／有限估分／假設與獨立審核 | 只對固定完整情境成立；其餘11個焦點目標、338任意組合與實服合法性未驗，不取代下列正式0／14 |
| D/H今日原王HP量測 | **1個情境／2個來源版本** | [逐API與全部HP寫入](../guild-boss1101-primary-hp-measurement.md)的186筆＝385004，main／coldCP與原語義全bytes相同；setup、host通知、commit及終局身分已核 | 限原王正生命／單調扣血範圍；回血、修正、重入、未知writer及其他情境須另驗。不是server gross或整體D／H通過 |
| B焦點：魔王／軍團邪神輸入 | **0／14** | 一般魔王來源0／12、UI軍團邪神0／2；兩配置來源分類及唯讀快取已保存 | 最終敵Card／覆寫／實際回合／特殊卡／召喚需按事前規則對真來源接受；群推廣另0／14，與歷史20分母分開 |
| G焦點：傷害→積分 | **Unknown／未定分母** | 既有魔王對照及[軍團邪神唯一訓練實測](../guild-boss-live-training-result.md)：個人+2116／共享淨減144051，與3%文字分列 | 必須實測原傷害、UI／server積分與結算，不能以傷害直接代積分 |
| B：玩家與敵方實例 | 0／1 | [當次338卡](../player-current-input-model.md)共同12欄固定profile出生來源綁定（327同輸入沿用＋11新增／CP），原327缺基礎AT／HP欄位不補；338成本原API＋338整份CP全等；同窗Common48B／cost166、8槽、繼續升階UI閾7及111正ID銘文記錄分域；972關／7137個legacy descriptor已回查；一般Story／Difficulty的1104次雙配置來源綁定、FirstBattle真XML及6個GuildInstance接收端已接通；Story0訓練7卡39技能／CP全等；Story1 raw25項事前預測全等，原一步初始化失敗；依原UI入場循環的2次exec／10卡48技能／CP僅作事後校準；Story2原UI循環5exec／13卡61技能／CP已接受；Story3／4各1exec／8卡42技能／整CP已各獨立接受 | **歷史黑箱逐關3／972依使用者指示暫緩；原20來源0／20留存，其中焦點14另列上方。群規則推廣原0／972、0／20及接受群0／25保留歷史，不再安排legacy新工**。原server內部軸0／972、0／20與給定response的client context6／20分列；完整模式覆寫、持有／裝備／布陣合法性未閉合 |
| C：明文與隱藏效果 | 0／1 | 243／243圖鑑Card各有一次原生終局；Python IR為1034 supported原始列；完整可讀規格獨立接受40／55／62／64／95／203／206／207／235／240／334，原包307／快取310個選定SkillID、聯集311；235兩版有限探針＋真正caller／再觸發與source contraction的12項完整獨審通過；[P43來源規格](../native-prototype43-powerup-source.md)另覆蓋277列／9形態、61持有實例，1631已有三卡自然觸發，其他分支未齊，不新增完整族 | **完整人類可讀規格審核通過11／125個選定Prototype族**；仍僅限兩份凍結manifest的宣告選定域，其他114族與極端／任意free安全未自動接受；oracle可執行不代替理解 |
| D：基礎流程 | 0／1 | 已有抽牌／等待／入場佇列、死亡／復活／複製、勝負與UI回合映射的指定版本證據 | 尚無覆蓋契約全部流程分支的封閉清單及整體驗收；個別時序回歸保持各自範圍 |
| E：抗性與互動 | 0／1 | 豪氣、異常、神速、物理／法術傷害、治療／吸血、反彈、復活／複製與304／311附加光環已有指定案例 | 每種效果的允許／免疫／bypass／驅散／到期／重入／疊加矩陣未齊；任意initial extra入口仍阻擋 |
| F：隨機與取整 | 0／1 | byte亂數帶、選取分支、部分float32及有號取整鏈已有原生差分 | 初始化隨機與戰鬥亂數來源須完整分開；全部算法的零、負、邊界、大值及分支域尚未封閉 |
| G：實服與持續回歸 | 0／1 | 魔王及地牢已有真來源的有限場面／終局對照，保留事前預測與事後補測之別 | 缺逐事件、跨模式及未參與調整的完整保留驗收；中途切Auto、未實讀回合上限等限制不取消 |
| H：分析輸出 | 0／1 | [機制搜尋契約及HP轉攻回補鏈](../boss-mechanism-engines.md)：5精確技能／17條款／9邊、59完整函式及412純來源核對；首自然2條件＋1CP的32項數值通過，具體斷環定位與王傷／HP成長曲線分列。舊比較與幻境來源保留；[偷攻鏈](../guild-boss1100-attack-feedback.md)D1成功150、C1／D2未實現，原位置與生存斷點有兩份分域分析及fresh1716核對；[賈詡支援](../guild-boss1100-jiaxu-support.md)使D1與一次C1成立，實療636後仍被下一3975半上限費用斷環，D2未發生；王已知9341與完整九筆HP收支均經分離分析；[反制來源圖](../guild-boss1100-percent-cost-countermeasures.md)另核共用gate、百分比後層與補師AT連結，未建立原韓當外授保護，停止盲加補師 | **穩定循環接受仍0**；全合法來源池、完整覆蓋與實服校準未齊；來源圖或局部試驗不得升格為最優陣容、勝率或伺服器積分 |

### 14焦點目標的條件可模擬狀態

**條件可模擬3／14；正式輸入閉合0／14**。每個目標只計一個已固定情境，必須正常CLI完整main＋coldCP、曲線／估分／假設與獨立審核通過；XML、草稿、constructor或舊benchmark不加分。[機器台帳](../../models/boss-focus-conditional-ledger-20261101-v1.json)逐欄保留兩版XML、SpecialSex／Card／Force、來源與缺口；各版本同ID未必同敵人。

| 資源／ID | 原包名稱／快取名稱 | 條件可模擬 | 尚缺的條件輸入／驗收 |
| --- | --- | ---: | --- |
| GuildBossLevelInfo／1100 | 董白 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |
| GuildBossLevelInfo／1101 | 张辽 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |
| SpecialBossLevelInfo／1000 | 魔\*诸葛果  | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1001 | 魔\*王平／魔\*许褚 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1002 | 魔\*花曼 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1003 | 魔\*辛宪英／魔\*陆逊 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1004 | 魔\*法正／魔\*孙坚 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1005 | 魔\*曹植 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1010 | 魔\*诸葛果 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1011 | 魔\*王平／魔\*许褚 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1012 | 魔\*花曼 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1013 | 魔\*辛宪英／魔\*陆逊 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1014 | 魔\*法正／魔\*孙坚 | 0 | 完整Card14／BP／tuple／limit／RNG及控制情境、正常CLI目標、main＋coldCP |
| SpecialBossLevelInfo／1015 | 魔\*曹植 | 1 | 指定情境已通；實服覆寫與server積分仍待校準 |

另6個GuildInstance保持獨立，不進14分母。兩新例80上限是情境輸入，不保證UI40；1015是mode7試打標籤，正式mode6未混用。新Begin依#9停在既有設計，沒有實作或新實戰。

B採用[可觀測黑箱終點](../native-encounter-blackbox.md)：固定來源／規則對實收最終combat投影逐欄驗證，保留外生RNG／UID等來源；不要求取得server原始碼，也不把回餵response的自洽當來源預測。逐關與群推廣各自計數，原server軸及[20項接收端對照](../native-encounter-producer-closure.md)另留。原歷史分母是runtime候選972＋20，現行主分母改為焦點14；原包939＋20及33缺列分開，FirstBattle／19個Vip不加入。25來源語法群仍須數值、缺省及覆寫分支審核後才能經驗性推廣；既有Boss／Story／Rog資料只作training，不回標未見驗收。

125是指定選取結果的Prototype族分母；快取原始節點的126種Prototype另含被遮蔽定義，兩者不混用。「完整規格10／125」只計依清單及獨立語義審核接受的整族，目前40／55／62／64／95／203／206／207／240／334；其他115族的既有子域不歸零。C40兩版各71，C62原包45／快取46、C64原包52／快取54，C240兩版各4；C203原包28／快取27；C95兩版各22；完整SkillID合計303／305，聯集306不能當兩版通用。機器[底帳](../../models/prototype-readable-acceptance-20261101.json)保存12項狀態，[不可變v10](../../models/prototype-readable-acceptance-20261101-v10.json)供查詢精確綁定。

目前排序：依魔王與軍團邪神已凍結輸入，優先找338持有卡的機制鏈、可持續增傷循環及爆發組件，先驗因果，再比較王本體傷害曲線；敵方輸入及積分校準保留必要缺口。單槽替換與牌序只是特定假說的驗證工具。取得難度另依使用者新分級約束，不把有配置當可取得或滿養成。舊週六四卡條件整理與幻境當期來源保留，V6活動價格2888元寶已由使用者確認，4888是誤記；新指定V6四卡的價值另算，不沿舊差集四卡評級。一般關卡與地牢暫緩，當前只離線。每批在下方變更紀錄指明推動的門檻、增加的子域與未變的整體狀態。

本次儀表批只建立A–H總覽及C的主驗收口徑，**不新增任何通過門檻、native運行或實服驗證**。已另完成304／311光環四檔的正式提升，見[光環生命週期](../native-extra-aura.md)；那批增加E的指定子域，未解除任意initial extra阻擋。

### 2026-11-01張飛啟動HP複製：推進C／D／E／F／H的有界假說，整體不升

[首個主場](../hp-engine-startup4-first-main.md)已原生終局456exec／1026events／UI12，但host onTrigger／exec混淆使整批失敗，CP0／accepted cases0，原raw完整。a12成立、UI5兩次415與祭舞局部重入成立，UI6 counter1不能再複製，供血者死前無receiveHeal；主王低階扣15717／HP成長1400／淨差14317分列。獨立2199項完整性及49項文稿核對沿用，沒有把未重播的main冒整批通過。中間host epoch3另被尾呼叫reset漏驗負例擋下；後繼epoch4只修guard與反向完整性，209來源／新24純例／453獨立核對READY，另先發布同輸入預測再root精確授權重建CP。C10／125、焦點0／14、A–H0／8不升。

另已保存[使用者指定V6四卡來源規格](../vip6-four-card-mechanisms.md)：20個星槽向量、110個含helper定義及其有序參數，含完整舊錯誤與更正的184份全文。可確認程昱C40算子存在讀currentAT的乘算鏈，尚未接受新增光環投放／生命週期／同輪可達及新隊伍王傷。這批推進C／E／H來源子域，不改C10／125、焦點0／14、A–H0／8，不提出升VIP結論。

[新四卡預註冊](../hp-engine-startup4-preregistration.md)從首次斷環追到415／C64的a12張飛在場前提，以及344重啟計數與再次複製的條件。只固定48→69→47→260、cost75／21槽、原14欄與全部技能；原205來源及負治療oracle修正歷史可查，獨立readiness287項通過後才待root精確授權。原始輸出先存，再核事件及王傷，未把來源圖當成功循環；完整C10／125、焦點輸入0／14、A–H0／8及正式29Unknown不升。沒有新增實服操作。

### 2026-11-01持有實卡週六比較：推進H條件子域，焦點B0／14不變

[338持有快照比較](../owned338-saturday-comparison.md)從25個實例組固定16編隊、兩條既有真帶，完成32條件＋2必要UID橋接／Auto控制＋1CP。原Card14、等級／星數／evolve與既有銘文／符文逐值保留，root雙worker含冷載入67.984秒；4403項獨立actual核對與derived封裝審查均通過，沒有因編報重跑native。

原六卡Auto主王淨HP減少83,355／431,377；只在本16候選、兩帶內，加入關索36／諸葛果155的8卡組兩帶同升至84,435／455,692，成本133→165。另3個兩帶前緣各有取捨，第一帶最高不能稱未來最佳；敵牆34格均少39,670，與主王淨HP及gross實傷分開。166只條件套用普通UI限制，8是預設槽不是卡數上限，8／10卡模式合法性、fresh profile、server積分仍null。原等養成四卡評級保持原條件，沒有合成同一排行。

完整模型、34輸入／結果、110UTF8 epochs及445節點來源圖已保存；raw gzip／CP與大trace仍明列local-only。這批增加H可重現有界比較，C10／125、焦點來源接受0／14、A–H0／8及正式規則狀態不變。軍團邪神實服來源另批計數。

### 2026-11-01焦點範圍與十族查詢：C至10／125，焦點輸入仍0／14

依使用者指示將主線改為魔王12＋軍團邪神2，原一般關卡3／972與地牢成果保留並暫緩新工。338出生技能索引、兩配置候選敵方／特殊卡／召喚typed圖與完整canonical來源已保存；卡746星域、三個未有同版getter的召喚pool與空SkillID保持Unknown。V6活動2888元寶標使用者提供，原4888已明確更正，活動即時可買未據此推定。詳見[焦點入口](../boss-focus.md)。

[95族](../native-prototype95-ignore-defense-bonus.md)完成兩配置各22列與12項獨立完整語義審核。原10main＋2整CP沿用，沒有重跑native。constructor先寫owner兩個忽略旗標，exec另依對位含200／203／206／207與共同條件作有號float32攻擊加值；1142的flat0仍有constructor行為。main34窗口／22add／14ctor，含CP38／26／18分列。

正式Query10實際98項回歸、兩fresh共16問與13 CLI（10答、3個指定拒絕）通過；unit的skip／xfail為0，unit／fresh的forbidden為0，13CLI為未注入audit的真module執行。44個95原始row完整保留。兩筆隱藏文字欄位1142／3510與兩份公開PrivatePolicy檔的guard誤擋已最小修正，原七次0test失敗、原CLI oracle缺口及各更正時期均保存。當前303／305個SkillID，聯集306，不把其他115族自動接受。

軍團邪神實頁及原XML同述每100傷害1分、每輪10次；目前只接受client/UI陳述，取整、聚合、特殊卡加分順序與server結算未校準。焦點B仍0／14、積分公式Unknown、完整A–H0／8，普通legacy不再作條件配隊的前置。見[整合收據](../../evidence/full-model-prototype95-query10-focus-integration-20261101.json)。

### 2026-11-01暴擊／無劍與七族查詢：推進C至7／125，整體0／8不變

[40族完整規格](../native-prototype40-critical.md)接受兩manifest各71列，保留觸發、條件、對位、控制、counter、float32數值及清除順序；12條語義經獨立完整審核。34個接受main加2個config CP與一個原錯oracle失敗分開，未因接查詢重跑。101是counter門檻，不是101%機率；40只增暫時AT，334忽略旗標另作族規格，不把無劍冒稱真傷。原100缺p4的清Rune校正、失敗缺trace／terminal與原014全文均保留。

統一registry只追加40，原六族37551B前綴不變；readable-v6／immutable-v7及最外玩家輸入v2固定完整來源。原六族、338成本／限制、取得v8、9原生子條款及29正式Unknown保持來源時期。正式純回歸、CLI／fresh與原生矩陣分別記在[整合收據](../../evidence/full-model-prototype40-query7-integration-20261101.json)。本批只加C完整族分子，B逐關／群推廣／原server與G、A–H整體不增加。

### 2026-11-01週六魔王批：推進B／H子域，整體0／8不變

新增[週六條件評級](../saturday-boss-evaluation.md)、[取得來源v6](../saturday-boss-acquisition.md)、[四卡機制](../saturday-four-cards.md)及[算力實測](../native-boss-performance.md)。2個真源基準加44個規格化替換條件完成；18次性能重播是同一條件重複，不另增加遊戲覆蓋。三次穩定商城快取把勢力包139個整卡與40個共用卡魂分域，V6／2888相對差集為王越65、于吉69、王平79、諸葛恪154；反向29卡也保留，不當成超集或保證獎勵。2888當次無顯示商品列；過窗為採集日曆推導，不能當作立即可買。四卡另在金券卡池，只能排除V6獨占，免費可得與真金付費專屬性仍未知。

這批增加B的取得候選來源與H的可重現條件評級／搜尋算力子域；沒有閉合972個legacy及20個boss／mode producer，也未增加完整Prototype族驗收。寶庫／幻境寶庫typed商品來源仍待補，正式29項Unknown不升格。原始失敗、source版本、私有媒體及完整trace留本機，正式模型提供欄位與雜湊；沒有將ignored原始檔冒稱新clone已附帶。

### 2026-11-01原生子條款與查詢批：推進B／D／H子域，整體0／8不變

新增[正式查詢](../evidence-query.md)與9項版本化`native_confirmed`子條款，直接回答牌空、end-phase覆寫順序、立即playerDie、獨立結果flag、半回合與UI換算、回合上限、抽牌等待及2201神速的已證子域。查詢同時保留29項正式Unknown／null，不提升整項規則或同Prototype其他技能；13項純測試及7次正式module實問、輸出拒覆寫與來源篡改驗證通過，沒有新增VM或實服對局。

單一facade已串卡、原配置星組技能、匿名持有時點、敵方raw覆寫及取得來源v6；未綁的狀態／抗性、effective技能向量與最終敵方producer保持具體Unknown。這是將已有原生證據接入正式可查資料的進度，不增加完整Prototype族分子；C仍0／125，972＋20個producer阻擋及G整體驗收均不變。

### 2026-11-01首族完整可讀規格：推進C主指標至1／125，整體0／8不變

[Prototype55修復城牆](../native-prototype55-wall-repair.md)的18個選定定義完成12項獨立完整範圍審核。累計80個接受case／profile紀錄及5次CP精確重播，共85次原生終局；6項shared helper API另計。規格寫出signed32牆治療／上限、普通與降臨caller、正值控制與到期、實際65暫時新技能owner／刪除，以及100重建保留Summon卻不派發的反例。未選p2=1、其他族全分支、合法養成與實服不升格；失敗oracle與舊pending版本保留。

正式提升[機器規格](../../models/prototype55-readable-spec-0433-v1.json)、[125族底帳](../../models/prototype-readable-acceptance-20261101.json)、[schema](../../models/prototype-readable-spec.schema.json)及[獨立接受收據](../../evidence/native-prototype55-full-selected-review-20261101.json)。底帳只將schema及本族當前規格位置重綁正式檔，另124族逐值不變；新clone可讀完整語義，原始trace／CP／runner仍依收據留在本機ignored，不能冒稱已附帶完整VM重播包。提升只做來源、結構與95個唯一雜湊引用核對，沒有重跑已通矩陣。見[整合收據](../../evidence/full-model-prototype55-acceptance-20261101.json)。

本批只增加C的完整可讀族分子1；A–H整體仍0／8，972個legacy與20個boss／mode producer及實服校準阻擋保持。前面各批0／125為各自歷史截點，不回寫升格。

### 2026-11-01第二族完整可讀規格：推進C主指標至2／125，整體0／8不變

[Prototype206格擋](../native-prototype206-block.md)的11個選定定義完成12項獨立完整範圍審核。6個固定減量全部有原生數值鏈；同參數／同flags及無SkillID分支的重複列採有源等價接受，沒有把11列都冒稱新跑。新增23個case／profile與3次CP共26次接受終局，42個calc helper另計；8個既有206／334／207→206案例沿原來源重讀，兩個已完成但oracle失敗副本保留且不加接受數。

可讀規格寫出signed32減法溢位、active門檻、同priority順序、正值NoPassive與真正複製／死復重入；真2664盾全吸收的一擊不進206、receiver或受擊回呼，而206減至0仍走延後回呼。由原生程式與原API形成前提，沒有手改技能、priority或盾值。原0回呼錯oracle及event欄位錯讀全部保留。見[整合收據](../../evidence/full-model-prototype206-acceptance-20261101.json)。

正式底帳以提交8c87f639的原檔為base，只換206、計數與接受metadata，再重綁206兩個當前規格locator；另124族及55的正式bindings／schema不變。舊base來源雜湊在該Git提交解讀，不能拿它比後來同路徑的新底帳。提升沒有重跑已通native矩陣；29項正式Unknown、972＋20 producer及實服阻擋保持。

### 2026-11-01幻境真來源v8：推進B／H子域，整體0／8、C2／125不變

[取得來源v8](../saturday-phantom-vault.md)以原生唯讀型別連結普通mode0與真正入庫後mode1兩份當期12格商品。普通商店為整卡7／100／121（Lv1、★1）及卡魂64／80；此次寶庫只有卡魂65王越×10、70宋朝×10、75南華×6、166程昱×6，整卡[]只限該快照。type15的7個正ID另由真正getSkillConfig／Name loader連完整配置，raw0仍混沌／固定SkillID null；這是名稱與配置接點，不增加技能效果驗收。

根代理依既有元寶授權，先在20次／gross3000處停止、財富66%，再登錄最多12次／1800的第二批；實際續10次到100%，總30次／gross4500。正常UI入庫後進度0且餘額未再扣減；沒有寶庫抽取／刷新、真金付款、卡牌分解或改動既有裝備銘文。4500只是一輪實際成本，不能當固定／期望成本或指定卡保證。原torn來源與逐次UI觀測保留，原始識別媒體／私有記憶體不提交。見[採集收據](../../evidence/full-model-phantom-source-collection-20261101.json)及[整合收據](../../evidence/full-model-acquisition-v8-integration-20261101.json)。

v6勢力139整卡／40共用卡魂、VIP差集及原活動日期均原樣保留；獨立「寶庫」、未來完整池、type1／14／18未讀payload、伺服器抽樣與免費資源收入仍Unknown。v7／v8與提升皆有獨立peer，沒有重跑native矩陣或把取得來源升為實服效果Verified。

### 2026-11-01兩類有源producer正式實作：推進B／D子域，整體0／8、C2／125不變

新增[FirstBattle](../native-firstbattle-source.md)及[軍團副本context](../native-guild-instance.md)正式typed入口。前者以固定兩manifest的原XML走原Card建構／六欄makeInfo；原XML缺ListStr，load回0但真正Login caller不檢返回值，因此保留0及已讀狀態，不假補節點或強制成功。原parser與兩版CP、明示false-stats／max80／原空命令的初始化另分來源時期；0步／0終局，實際Login／Dialog／Auto政策未完成。

軍團副本ID1100–1105按真正config getter回查兩版共12列，request原codec完整往返12組、40拒絕例；1個新人工response刻意不同於XML，67微步及1CP共2終局精確。最終Card／BP／RNG／tuple仍必填，只有回包當時選中config的正limitTurn×2供應上限80；request與callback-time ID分開。實跑來源adapter002／runner003，current004僅host token及雙時間selector純delta，未回標舊native執行。ASCII限定strcasecmp依賴另有原callsite與真XML輸入域，不替換遊戲效果。

新增可在新clone執行的FirstBattle5項與Guild12項純回歸，guard禁止ignored來源、外部ELF／VM建構等；移位及metadata調整未重跑已通native。13個正式程式／模型／合成fixture／測試subject和140份來源引用由root核對，並有來源、正式提升及新測試的獨立peer。Guild保留一份宣告的人工對局／CP壓縮證據，原始實機媒體與完整FirstBattle本機raw不提交。見[整合收據](../../evidence/full-model-source-producers-integration-20261101.json)。

本批不是把972或20個server生成器判完成，也沒有新增完整Prototype族、玩家合法性或實服通過；正式29Unknown及既有core不改。

### 2026-11-01完整規格接入統一查詢：推進B／C／H可查子域，整體0／8、C2／125不變

[新的查詢層](../accepted-readable-query.md)直接接正式55／206規格、接受底帳與取得來源v8。`prototype 55/206`回完整規格；Skill僅精確18＋11個選定ID，在兩份指定manifest／ELF及全部attrs／有序param相同時才回`accepted_readable`。其他123族、未選同族ID、900被遮蔽定義、第三版或不同ELF不繼承接受。這個29個SkillID與29項正式Unknown規則是不同計數單位，不能互換。

正式16項純測試及10個CLI實問通過，fresh composition禁止ignored來源／外部ELF／VM建構仍可查。原native_evidence、query_facade、basebindings、data及readiness不改，9子條款與29Unknown保持；取得v8的卡魂／名稱binding不等於已抽得、持有、合法、免費或付費獨占。舊CLI及改動前的evidence-query文件來源在原Git提交精確解讀，舊doc時期另保留，草稿16／13.834秒與正式16／12.298秒不混。首次整合漏標舊doc時期的失敗收據保留，未忽略hash。見[整合收據v2](../../evidence/full-model-readable-query-integration-v2-20261101.json)。

另只澄清206文件一句：減傷請求、raw HP欄變化、receiver回傳／callback傷害要分開，避免「截斷致死」被誤解為raw HP必夾0；其公式／機器規格／原案例及接受數不變，未重跑VM。

### 2026-11-01升階真來源codec：推進B子域，整體0／8、C2／125不變

[升階238／239](../native-card-evolve.md)以原writer／parser完整往返32／84B；response順序為3個i32 header、Card60B、Pill8B，最後opaque scalar。兩版各2組人工來源，保留UID1→1／evolve5與UID1→2／evolve7，原getMaxLevel回70／90。client發原UID，server回完整Card；原callback不比較兩UID、不自行加evolve。Card stride64與payload60B分開，含`+3a`，尾4B未被parser寫入／不由wire重建，沒有假命名padding。

4個主exchange加1次CP重解碼，20負例與失敗後20次拒續用有源；0battle初始化／終局、0Cocos callback／庫存更新，不能加為5場戰鬥。原前置4pure、事後5saved及正式9pure分時期保存；正式fixture內只有人工UID1／2，fresh guard禁止ignored／ELF／VM建構仍通。移位未新跑native，原24函數／source與獨立peer保留，見[整合收據](../../evidence/full-model-card-evolve-integration-20261101.json)。

這個入口只接受明示synthetic離線來源；server持有／價格／消耗／實際升階值、完整登入cap、Common全載入、Pill所有權及裝備合法性仍Unknown。它增加有源資料轉換，不增加完整Prototype族或29項正式規則的Verified狀態。

### 2026-11-01第三族與查詢v3：推進C至3／125及H可查子域，整體0／8不變

[207物理傷害上限](../native-prototype207-physical-cap.md)的48個選定定義完成12項獨立完整審核。新增23個case／profile與3次CP共26次接受終局，64個207 calc事件；147組helper包含7組既有重疊，新增數值對為140。自然owner7／13／79、13同alias死復、100新owner、65法術selector排除、priority0先於206及同priority先後均有具體來源；舊18主案例加1CP保留原時期，不加成這批新跑。signed8 replaybyte不被RNG參數夾值，門檻算法也不證伺服器均勻機率。

兩個錯oracle／表述留原件：接收350可以使raw HP由1到−349，receiver回傳／回呼卻為1，兩者分開；沒有一般incoming>0閘，只有正盾把剩餘吸收至非正時跳過type2。完整來源及兩次metadata差分peer見[原子整合收據](../../evidence/full-model-prototype207-query3-integration-20261101.json)，沒有為修文件重跑VM。

正式查詢本批16pure／11次CLI與兩版fresh guard通過，精確77個ID接受、其他122族Unknown；原始C207結構只用兩個明示typed adapter投影，不改列／參數。不可變v3、current鏡像及新binding／default同批更新；歷史v1仍綁舊hash，當鏡像不符即拒答，不會默認繼承3族。55／206、其他124族原紀錄及schema逐值不變，9項native子條款／29正式Unknown、972＋20 producer與實服校準阻擋不變。

### 2026-11-01監工事實更正與B主分子：推進B來源可追溯性，整體0／8、C3／125不變

[地牢實際銘文賦予](../live-rog-inscription-choice.md)補上11月1日00:18操作後觀察，完整保留原候選時點尚未賦予的舊文。事前固定2063／模式Card49，模式8卡唯一已解析卡欄變化為49.inscription0→2063；賦予前後主帳327卡按私有真UID配對，完整64B均相同，110筆銘文ID／數量0變動（109正ID＋raw0）。這是兩穩定窗的client不變量，未證server永久隔離／完整合法性；沒有新效果或模式通過結論。

幻境30次抽取後另一次只讀捕捉為338卡／112筆（111正ID＋raw0），新增11卡／2正ID，原327卡完整64B及原109正ID數量仍全等；raw0數量33302→33332。不同時點分開，不能把後續新獎勵說成庫存完全不變，也不能把新的338當成舊統一查詢已更新持有來源。原比較及原始識別輸入留本機，正式只存去識別來源／彙總／限制。

本批在B儀表新增嚴格主分子0／972、0／20及分開的6／20接收端子計量，兩版40列對照經獨立source peer；沒有新VM或為計數降低標準。監工要求下一批至少動一個主分子，目前不能據實達成：已閉合的是給定server response的client轉換，真正server規模／抽樣／裝備／當前HP／tape生成仍缺證據，FirstBattle又在原分母之外。接續限定manager／時鐘實驗及可取得的真來源，不預先宣稱server閉合。

### 2026-11-01第四族與版本域查詢：推進C至4／125及H，整體0／8不變

[64屬性參照覆寫](../native-prototype64-attribute-copy.md)完成原包52／更新快取54個定義的12項完整語義接受；新增6623／7063只屬快取。算法區分永久AT setter與暫時AT、直接HP setter／MaxHP只升、base不變、cap可降低已超限值，以及p2=2真正選最高HP的分支。真正65暫時新技能／刪除、100新owner、同alias死復及202死亡回呼重入均核；舊40API／40CP／6終局與新5主案例＋2CP、77entries／28setter保持各自時期，失敗fixture／posthoc不刪除。

新查詢只加一層可擴充registry，原三族實作／v2binding／immutable-v3逐bytes不變。每manifest核精確selected原rows、attrs與有序children，整份雙域spec不裁切；原包6623／7063回具體Unknown，不補卡牌或技能配置。四族總數原包129／快取131、聯集131及C族4／125各自計，其他121族仍Unknown。歷史partial來源只供有源ELF policy，不把其舊狀態升為full。

root終審重現一份只改accepted_full_spec SHA並重pin的矛盾底帳原先仍會接受；新增完整file／bytes／SHA ref一致性守門後，同輸入拒答。原正式17pure／12CLI及反例保留，新18pure與兩版6相關CLI／fresh全部通；17舊方法AST不改，不為metadata修正重跑原生。current鏡像、immutable-v4與binding／default同批提升，B主0／972、0／20及9子條款／29正式Unknown不動。見[整合收據](../../evidence/full-model-prototype64-query4-integration-20261101.json)。

### 2026-11-01玩家三欄限制：推進B有源實例約束，整體0／8、C4／125不變

[玩家普通牌組限制](../player-ui-limits.md)原生來源與新實讀分開：Login RoleBase+50／+54經Role+58／+5c assignment到Client，標準布陣取cost上限及signed min(raw,8)牌組槽；Common+17c由MaxEvolveTimes載入，只有繼續升階母卡選擇UI gate，不能代Rolelevel、場上單位數或所有既有卡合法性。根代理這次24reads／21412B、12region二讀相等、helperclosed，三raw值為166／8／7。

正式source／capture exactcopy，callback只換SOURCE locator，原11test methods與Memory AST保留，另11項正式fresh pure禁止ignored／ELF／VM／process／network仍通。原observer hash指原採集時期，不回標成新formal模組；完整raw callback journal只留私有本機。源、資料與正式提升都有獨立peer，見[整合收據](../../evidence/full-model-player-ui-limits-integration-20261101.json)。

這批增加三個有源玩家UI限制欄，不閉合登入session、CommonLoad／有效manifest、持有／裝備成本／衝突／全模式合法性，player_legal保持null。現有統一查詢的持有／binding不偷偷更新，後續需明示資料provider接入；B主0／972、0／20及給定response6／20、C4／125、9子條款／29正式Unknown保持。

### 2026-11-01第五族豪氣與查詢：推進C至5／125及H，整體0／8不變

[240豪氣](../native-prototype240-hao-qi.md)兩固定manifest各4個原始定義176／2200／3221／6756已通過12項完整語義接受。同步type11 onTrigger先重建owner目標、共用條件重設counter0並設active88，當下gate已會抵抗；稍後簡短exec只更新89／顯示，不是noop。stealth、正NoPassive、非負incoming、negative的240／230序列及只略240的bypass各有原碼與有界caller。原包／快取吸攻4126、吞噬4191參數差異不可合併為一張免疫表。

18合格主案例＋4個config checkpoint完整結果重播與6個前置反例分域；舊180API／8終局保持原時期。65非magic排除、100真正新owner、同alias死復／再入場與真正送還兩gate／NoPassive清除均有來源。原NoPassive1000前置失效、4191己方target未到位、counter99999錯checker等保原稿／raw，修oracle不重VM。空Name／Description的3221不補空效果，附身等其他狀態不繼承。

同一registry增加typed240並綁自己已接受spec的ELF來源，不借64的partial policy或串wrapper；五族原包133／快取135、聯集135及其他120 Unknown分開。原64完整11755B前綴、全族完整accepted_full_spec ref守門、親代三族／v2binding／舊tests／v8／9／29不變。15項新formal純測、11個CLI及兩版fresh通，無新VM／UI／帳號操作；current鏡像與不可變v5／新binding default同批發布，見[整合收據](../../evidence/full-model-prototype240-query5-integration-20261101.json)。B主0／972、0／20與給定response6／20不變，166／8／7玩家UI來源仍不等於全合法。

## 模型如何執行

主要後端現在是 [native_battle.py](../../src/sanguo/native_battle.py)：在隔離的AArch64 CPU模擬器內執行已凍結 `libMyGame.so` 的原始戰鬥函數。卡牌、技能、狀態、目標選擇、數值、出場、死亡／墓地、召喚、複製、復活、兵法及判勝由原生程式處理，沒有把未翻譯的Python效果替換為空效果。

[native_oracle.py](../../src/sanguo/native_oracle.py)載入ELF與重定位，只注入已列明的檔案、有限libc及單執行緒ABI邊界；未知函數／資料import、錯誤輸入與超預算會失敗，不產生可用戰果。原生碼與素材不在真實遊戲程序內執行，這些運算不會消耗帳號資源。

每次戰鬥先經八表完整回查：CardBaseInfo、CardSkill、Skin、NumberConfig、Strategy、StrategyExpConfig、CardPool、Inscription。卡池缺失會影響召從、不可複製及排除卡；銘文表缺失會漏掉跨Prototype衝突；NumberConfig缺失會把兵法數值讀成0。因此僅有「程式能跑」不足以通過啟動門檻。依據見[依賴審核](../native-dependencies.md)及[原生整合證據](../../evidence/native-battle-bootstrap-0433-20261031.json)。

卡牌、雙方城牆、額外技能／預置卡、兵法、內部turn上限與亂數帶均在start前回讀原生狀態。六欄人工入口的SpecialInfo接受凍結XML節點；新完整Replay入口另外經原始JSON parser讀取完整Card及SpecialInfo。兩者均使用原生條件，未知欄位不補值。

## 全量資料及兩種範圍

| 快照 | 卡牌配置 | 原始技能節點 | 唯一SkillID | Prototype | 圖鑑列名 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Google APK0.43.3／102 | 472 | 4261 | 4261 | 125 | 241 |
| 2026-10-31更新快取候選 | 477 | 4333 | 4332 | 126 | 243 |

安裝包52份config XML已完整索引；快取候選以28份從研究模擬器app資源目錄唯讀取得的XML覆寫，另外24份引用原包。登入UI版本0.43.3.18是範圍上下文，不是XML內嵌版本。最新唯讀實機對照已確認實際載入477張Card與4332個唯一Skill的全部選定運算欄位，和原生讀取候選XML的結果零差異，見[全量對照](../../evidence/live-active-config-match-20261031.json)。這不等於已驗證全部52表的FileUtils搜尋優先序或伺服器等價；舊候選manifest不回寫升格。

快取Skill900有兩筆不同定義。原生載入器及實際lookup證明採第一筆Proto58，第二筆Proto66保留為shadowed，沒有無聲覆寫或丟棄。見[鍵選擇證據](../../evidence/native-config-key-resolution-0433-20261031.json)。

| 模型／資料 | 入口 |
| --- | --- |
| 所有CardID、各星技能、level成長、造型、銘文／符文及參數向量 | [GameCatalog](../../src/sanguo/game_catalog.py)、[原包底帳](../../models/game-catalog-0433.json)、[快取底帳](../../models/game-catalog-runtime-20261031.json) |
| 逐SkillID可解釋Python IR | [SkillRegistry](../../src/sanguo/skill_registry.py)、[快取覆蓋](../../models/skill-coverage-runtime-20261031.json) |
| 原生任意明示卡牌／兵法／特殊條件場景 | [NativeRunner](../../src/sanguo/native_runner.py)、[可運行範例](../../models/native-core-example-v1.json) |
| 敵方關卡身份、卡位與覆寫 | [EncounterModel](../../src/sanguo/encounter_model.py)、[關卡覆蓋](../../models/encounter-coverage-runtime-20261031.json) |
| 原生條件、亂數帶及選取邏輯的獨立模型 | [native_conditions.py](../../src/sanguo/native_conditions.py)、[native_random.py](../../src/sanguo/native_random.py) |

Python IR目前只完整表達特定參數子case：34族有明確分支；快取4333原始列中1034 supported、626 partial、2673 unsupported。這是**Python翻譯層**的覆蓋，不是把其餘原生效果判成不存在；原生後端執行原始實作。兩種後端均保留 `domain=hypothesis`，不冒稱現行遊戲已校準。

## 基礎機制已補到的具體規格

- 既有手牌先減等待，再抽新卡；新抽卡不同次減等待。就緒卡同批放完，之後才依優先佇列處理入場效果。
- 每張卡依序完成技能、普攻及收尾；新召喚、被動、傷害、移動／死亡與入場技有各自的佇列優先權。
- 原生復活helper回手牌，滿則回牌庫前；另有固定回牌庫helper。不能把復活、重生、模板召喚與複製合成同一操作。
- 豪氣、天罡、被動封鎖與各種控制的門檻不同；Proto65建立臨時技能、執行、刪除，並非永久偷學。Proto100重建Card，並非複製敵人當下受傷／增益狀態。
- 將緣條件包含自身，還有額外勢力／性別及有序萬用見證規則；不能用名稱相似或簡單AND代替。
- 戰鬥亂數是可回繞byte帶；選卡有「全選不耗值」及「過濾後逐張耗值」等分支，輸出按位置排序。Python seed不等於原生同seed；關卡初始化的 `std::rand` 是另一個來源。
- 牌庫、手牌、場上全空可觸發結束，墓地不計；不必先把城牆打到0。結算中超時、牌空、HP有先後與覆寫，`timeOver`及`downWin`可同真，不能把單一flag擅自換成勝率或平手。
- 已從實際UI更新函數確認 `ceil(nativeTurn/2)`；原生預設80對應UI40回合，180為setter上限。魔王等三條開戰路徑將配置limitTurn乘二。

完整函數位址、雜湊與適用邊界見[原生機制](../native-mechanics-complete.md)、[勝負／回合](../native-victory.md)；已確認的是指定原包程式，未把所有大類正式規則升為實服Verified。

## 已做的運行與審核

[全圖鑑測試](../../evidence/native-guide-runtime-check-20261031.json)對243個不同CardID各建立一場明示人工對局：**243／243原生終局，0執行失敗，觀測到103種exec入口**。每場都從同一已驗八表checkpoint復原，完整原始trace以gzip留本機並逐檔核對雜湊。

另有7組較完整原生整合案例，包含兵法、更新快取新卡、曹植卡池召從、VIP敵方陣容、五張預置卡與特殊勝利條件；各例checkpoint重播的完整狀態及觀測一致。這些均是指定輸入的軟體測試，不是實服同條件戰報。

獨立審核已找到並促成修正：有號HP解碼、資料import靜默0、strtod不支援格式假成功、最後一步誤判超限、半初始化失敗後繼續執行、零指令預算取消上限，以及未載卡池／銘文／兵法數值表的缺口。原生函數未被Python效果override；所有IO／ABI邊界和不支援範圍留在收據。

前批完整軟體測試333項通過、0跳過；CLI範例也由該批最終程式完成205個microstep並保留runner指紋。資料驗證及SQLite重建通過。檔案雜湊、測試原始記錄與後續阻擋見[整合收據](../../evidence/full-model-integration-20261031.json)。

「建構成功」「進入exec」「效果成功」「分支覆蓋」「實服校準」分開統計。243張各一種人工對手／星級／等級／亂數帶不等於全組合、全合法養成或所有分支已驗證。模型不輸出配隊推薦或遊戲積分推算。

新增[豪氣與異常互動回歸](../native-interactions-affliction.md)：兩配置各90個獨立原生API路由格，另8次完整自動對局（含2次checkpoint重播），7個新測試全部通過。實際鬼球caller對裸卡可落昏迷、對豪氣未落地；真正妖刃／鎮魂caller則能在豪氣卡上產生重傷／鎮魂。checked入口、unchecked入口與direct介入分開，沒有把低層API可通當一般技能可穿免疫。重施、0／負小值、封被動與選擇清除也有指定差分；神速、附身、死亡／復活繼承及整體E／F仍未驗收。詳見[本批整合收據](../../evidence/full-model-interactions-integration-20261031.json)。

全量能力探查另發現非空`extra_skills`入口有原生current-iterator生命週期阻擋，真正producer仍未閉合；公開runner現於啟動VM前明確拒絕非空`extra_skill_ids`。沒有用手寫迭代器或偽技能補通。這與已驗證的ExtraCard預置、銘文／符文槽及本批互動案例是不同入口，不將它們混算完整支援。見[靜態原因](../native-extra-skill-block.md)與[preflight回歸](../../evidence/full-model-extra-skill-block-20261031.json)。

補充[兩個Prototype499的用途審計](../native-null-skill-499.md)：原生銘文候選載入器明確排除ID1145／1146，兩份52表卻都缺相應Inscription條目；工廠null與候選排除已證，真正producer仍Unknown，沒有補noop或宣告契約C通過。這批只有靜態來源審核，沒有新增VM／實場效果覆蓋。

新增[第二場地牢條件預測](../live-rog-stage002-conditional.md)：預測先推送後，實際UI12勝利、城牆16843／2130、四場位AT／HP與四次兵法序列吻合。遊戲自然停在首個兵法點後才按Auto，字面不中斷政策未成立；max80未成功實讀、完整G仍未通過。成功後觀察到進度0→1及下一關銘文popup，尚未選取銘文。

新增[一般關卡context綁定](../ordinary-context.md)：以真正開戰的Story ID與Difficulty零基索引，嚴格對回兩份配置各552個既有encounter來源及原XML片段。10項純測試與1104個來源身分回查通過；這只閉合來源身分，XML到最終敵Card、rune、初始化抽樣及server response關聯仍未知，972個legacy關卡未因此解除阻擋。

新增[地牢銘文候選模型](../live-rog-inscription-choice.md)：唯讀取得五個Inscription ID並由原生consumer接回名稱與技能配置；首份torn保留、第二份穩定。第一項修葺4顯示1040，尚未確認或賦予，未操作主帳既有銘文；1618／1620／1621的候選與模式池路徑仍與server產生器及實際效果驗收分開。

## 敵方關卡模型仍在完成

快取共1012筆encounter、7340主要卡位、575預置特殊卡、449勝利條件。每張敵卡保留encounter／slot身份、原XML位置與覆寫，不回寫成玩家通用卡。

212個表面無id的卡位其實有RandomCard候選，另有271個隨機銘文卡位；已解析候選，並識別出獨立的初始化RNG，尚未接入其完整原生生成流程。40筆direct-producer關卡的203主要卡位、全部575特殊卡已綁原生六欄；其中20關能在補齊顯式玩家／tape／回合輸入後啟動。其餘972個legacy關卡的CardLevelInfo到runtime Card／server payload，以及20個boss／mode關卡的覆寫tuple仍未閉合。196個rune欄未被該legacy loader讀取，不能套另一條路徑的規則。

449條勝利條件可交原生SpecialInfo解析，但它們全部位於legacy關卡；不能因此把整關標為可執行。來源與逐項阻擋見[producer證據](../../evidence/encounter-producers-0433-20261031.json)及覆蓋底帳。

## 執行與重建

一般資料檢查仍只需Python3.12標準函式庫。原生後端另外使用固定版本 `unicorn==2.1.4`、`pyelftools==0.32`，可安裝專案的 `native` optional dependencies。本機已將這兩個依賴安裝在 `outputs/native-oracle-deps/`；原生二進位只留外部，必須符合凍結SHA。

```powershell
$env:PYTHONPATH = 'src;outputs/native-oracle-deps'
$env:PYTHONIOENCODING = 'utf-8'
# SANGUO_NATIVE_LIBRARY 指向本機已凍結的libMyGame.so；憑證不用作原生運算輸入。
python -m sanguo native-run --scenario models/native-core-example-v1.json --output outputs/native-example.json
python -m sanguo.game_catalog --manifest evidence/client-resources/runtime-cache-google-20261031/manifest.json summary
```

輸出拒絕覆寫，完整結果保存後CLI只顯示摘要。原生後端缺依賴、表未初始化、輸入回查不符或未達終局均不回報完成。舊 `model-run/search/compare` 繼續作Python IR局部研究；[六卡舊版](../executable-model.md)與720牌序排名屬歷史候選，不應作目前遊戲推薦。

## 持續工作與完成門檻

### 2026-10-31接續：魔王覆寫與玩家限制

新增[原生關卡生成](../native-encounters.md)與`NativeEncounter`：972個legacy關卡、7137個descriptor均由真正`BattleInfo.load/getCard`完成回查，含212個RandomCard與271個隨機銘文卡位，有限libc返回值與戰鬥亂數帶分離。四類明示實驗bridge已完成原生對局及重播，含真正達成特殊勝利條件。這仍不是已找到client/server最終Card producer；972關的正式完整對局狀態保持blocked。

進一步找到154個RandomCard候選另帶rune，而此legacy loader不讀。新wrapper將其74個卡位，連同196個外層rune卡位，共270個卡位／34關保留阻擋，不能自動補成rune0。大型LevelInfo XML清理曾超出2M指令預算，原失敗保留；只對具固定雜湊的XML刪除解構子提供20M有限預算，原始戰鬥函數與原core未改。

新增[魔王初始化](../native-boss-initialization.md)及`NativeBossBattle`，將三條原生response producer的欄位明示綁定到原始`initPlayers`。原包／快取候選共8個完整人工對局，從配置checkpoint重建後trace及觀測一致。這使有來源的tuple可以運算；20筆XML配置仍缺真正response欄位，不能把`baseHP`當當前血量。新證據也更正舊producer文字：覆寫的是currentHP及HPBase，maxHP保持原卡值。

新增[玩家養成／裝備約束](../native-loadout-legality.md)及[LoadoutModel](../../src/sanguo/loadout_model.py)，檢查明示evolve的等級上限、配置養成／星數上限、造型對卡與滿星、銘文／符文分類及各自門檻，並提供兩個有方向的原生衝突查詢。未知evolve不借六欄makeInfo的0；JSON `bless`不等同銘文技能槽。檢查通過也維持持有與實服合法性Unknown。

快取新增rare9銘文與rare3符文依凍結UI都需evolve8，但同一快照MaxEvolveTimes仍為7。保留此候選版本衝突，不能為讓新項目通過就放寬上限，也不能外推伺服器永遠不可用。

前批未閉合的完整Card初始化已由下節新增管線補上；六欄makeInfo仍保留原本人工案例範圍，不把兩者混為相同輸入。

本次三個新模組的29項針對性測試全部通過、0跳過，含真正原生整合；原core與既有關卡底帳未改。獨立審核指出的造型滿星漏檢已補入回歸。版本、來源／測試雜湊、人工限制算例及仍缺的完整驗收見[接續整合收據](../../evidence/full-model-continuation-20261031.json)。本次沒有重跑未變更的前批333項，不將兩批數字冒稱一次新的完整suite。

使用者已取消半小時排程；automation-8已刪除，改成本對話的active goal持續執行完整建模及審核，無固定排程間隔。歷史收據保留建立當時狀態。完成仍以[完整模型契約](../full-model-contract.md)及最新實證為準，不因單批變更提交或全圖鑑單例跑通就停止其餘建模。

### 2026-10-31接續：完整帳號實例、真Replay與首場校準

[NativePlayerBattle](../native-player-initialization.md)經原始RapidJSON／Card parser保留14欄及64B原生Card，evolve、exp、獨立銘文／符文不再由六欄0取代。實機持有327張卡、171個模板ID，兩次完整私有讀取一致；匿名模型全部通過原生完整欄位回查、evolve上限及普通出生AT／HP對照。這不是327場完整對局，持有與已知裝備限制通過也不自動代表各模式伺服器合法性。詳見[持有實例](../owned-roster.md)。

[NativeResponseBattle](../native-response-producer.md)把七條原始Message writer／SocketPackage parser接到runtime Card；22個完整人工對局與checkpoint重播通過，另12個NaN／Inf負例明確拒絕。它閉合client對response的消費，伺服器如何產生一般關卡response仍未知。[NativeReplayBattle](../native-replay.md)另外接完整雙側初始Replay、SpecialInfo及原生兵法command setter；11個測試方法、6場人工終局及重播通過。BP+0x60、Card+0x3a、Dialog、初始RNG位置不能由JSON表達的非零來源保持阻擋。

[牌組成本與限制](../native-deck-constraints.md)已以實機上限及原始getter檢查。目前選中普通牌組6卡、8槽、cost133／cap166，兵法ID11／Lv60；不套成所有模式固定限制。實機追查還更正一項原假設：CommonConfig loader只讀銘文L1至L8，L9位置來自BSS的0，XML中的L9=4未被該loader讀取；29個舊成本輸入加rare9案例共30個重新回查通過，保留原錯誤fixture及差異。

[唯讀快照](../live-battle-snapshot.md)與[初始Replay來源](../live-replay-snapshot.md)透過受限[本機ADB通道](../read-only-memory.md)取得；雙讀一致才有state，torn／場景失效不使用。首次實場為魔*曹植免費試打：使用真實9卡、256B亂數帶、兵法指令及具來源的魔王覆寫，離線515個microstep終局。初期turn5／phase2所有已解碼欄位完全相等；結束前後UI回合12、雙方城牆538／9960329、敵方5卡AT／HP和手牌符合模型，分屬未遮擋卡值及結算畫面，沒有合稱同時取得完整終局。魔王大HP顯示經f32，不能直接拿UI整數當底層int32。詳見[試打校準](../live-boss-calibration.md)。

UI分別顯示基礎832、倍率1.83與總分1524，與原生淨HP差83355分開保存；三個可見標籤不能當精確乘法，server damage→pts公式尚未知。只有一個實場和可見終局約束，尚未取得終局全部內存欄位／逐事件完整對照、保留對局及所有分支驗收，正式29項規則不因此自動升格。本批原始記錄與來源版本均保留，原生core未修改。

此批消耗一次試打：確認窗0元寶，元寶8075及正式挑戰10前後不變，試打20→19。程式版本、各批測試與獨立審核集中於[完整輸入接續收據](../../evidence/full-model-live-inputs-20261031.json)。研究模擬器保持運行。優先閉合各模式輸入、裝備／養成邊界、未測互動、保留實戰及計分，再完成最終獨立審核；卡牌分解／熔煉、既有銘文改動及真金付款持續禁止。

### 2026-10-31接續：全配置建立、Def與保留對局

[全配置能力查詢](../native-capabilities.md)完成477模板／2134個配置星域、4332次factory（4330非空、2個499 null）、365個裝備／造型、31組Proto98完整召喚候選及245個wrapper目標／型別閘回查。固定引用閉包3890→4119，剩213個ID仍保持未分類，不能稱unused。這批零戰鬥microstep，沒有把建構成功升格效果驗證；非空初始extra的失敗仍使`construction_complete=false`。

獨立審核另修正能力輸出的ABI解碼：原`getArbitrarily`的W0值4294967295其實是signed32的-1，否則會把普通卡誤當萬用條件。v2保留原native來源，只從舊報告派生2500個getter profile，2495個此類sentinel改為-1，反投影W0後與原物件全等。新8項純測試通過、5項native明確跳過，沒有冒稱以新source重跑原矩陣。

[獨立Def Replay](../native-def-replay.md)依兩個原始selector欄選擇真正`initPlayersDef`，兩側constructor均false-stats；完整Card64B、BP、SpecialInfo及command保留。6項測試通過，兩場65／59步人工對局及checkpoint重播吻合；普通路由的66個暴露快照對照僅限該fixture。Compete response的HP前處理未套入這條保存後Replay路由；Expedition另有下節的新Replay入口，Extends及未接的response前處理仍待閉合。

[第二場保留對局](../../evidence/live-boss-trial002-validation-20261031.json)在取得初始Card／tape後、恢復Auto之前固定完整預測，且`df51168`於終局前同步GitHub。原模型1074個microstep，預測UI19、城牆0／9960329、6次兵法及可見雙方卡AT／HP全部吻合。這是指定相同牌組／魔王的新亂數帶條件預測，沒有把UI當全部terminal VM；原預測不修改，積分4312／1.83／7892另記為伺服器顯示資料。

新[站位解碼](../live-battle-snapshot.md)補上原生`Card.position`，和deque索引分開。死亡可先erase列表，回合末才重編position；phase4城牆歸零提前結束時，畫面保留空位。事後用原第二場輸入重跑，1074步完整原trace逐項相等，新增observer讀到呂布deque index0／position1，符合畫面第2格。此欄是事後觀測補充，不回填成原先已預測的站位。

本次第二場再用一次0元寶試打，試打19→18；累計兩次、元寶8075及正式挑戰10不變。新批的版本、獨立審核及驗收界線見[整合收據](../../evidence/full-model-coverage-holdout-20261031.json)。全目標仍在持續，未進入推薦。

### 2026-10-31接續：true-stats、神速及數值鏈

[Expedition Replay](../native-expedition-replay.md)接真selector4／11及`initPlayersExpedition`，兩側constructor實際W3=1。raw float32 AT／HP向0截為current值，base及maxHP保留原生對照；birth、start及首次draw的`resetAttribute(false)`前後均回查。兩場65／68步及checkpoint重播、6個constructor邊界探查、來源拒絕域通過，共6項測試。負值只限人工來源；不重套原response的carryover前處理，也不稱整個模式已實服驗收。

[神速](../native-haste.md)精確綁Skill2201／Prototype62／params `[100,3,1]`。3項測試覆蓋兩配置共16個原生方法情境與各自checkpoint重播，另4次完整原生運行。最慢／最快與首個平手、空手牌仍耗機率亂數、機率失敗、滿5場時wait0留手牌，均保留來源。完整時序例先放完ready batch的220與4，再於phase2讓58等待3→0、同microstep specialSummon入場。等待由原draw形成，未手改。

「附身」及近字面詞在兩份52表、原生symbols查詢均未綁到明確技能；附命7005／Proto64及傀儡背景文字沒有alias證據，保持Unknown，沒有拿化身／複製替代。62族45／46列與6302版本參數差異也保留，不能因都叫加速就合併。

[傷害／吸血／治療](../native-damage-heal.md)的5項測試包含14個自動案例及4次額外checkpoint基準／重播，共18次原生終局，另有直接heal及f32／signed32邊界。原AT332、減105後實扣227，吸血按實際event得到90，再受重傷37%得到56；合併一次取整57的候選被排除。格擋700至0、上限200至80及所測334 bypass都有實扣／返回event／FIFO／heal鏈回查；同步與遞延caller分開。人工API的INTMAX加法wrap另存，不當正常可達技能或全算法結論。

本批原生core、既有配置及帳號均未變更。各組測試分開驗收，未重跑原333或243單例，也未新增配隊建議。版本、失敗沿革與獨立審核見[整合收據](../../evidence/full-model-expedition-haste-numeric-20261031.json)。

### 2026-10-31接續：復活身分、地牢狀態與時間來源更正

[復活／複製](../native-revive-copy.md)新增5項原生回歸。兩配置各一場完整自動重生案例及checkpoint重播，共4次終局，均保留同一BattleCard及永久技能物件；另18個原方法情境分開核回手牌／滿手回牌庫、鎮魂值0與正值、原模板複製。所測100配置建立新實例，保留ID／level／star／skin／第一裝備，exp／evolve／第二裝備為0；受傷與增益不照搬。人工移墓API、真致死caller及全自動流程明確分開，未外推所有復活或召喚清理分支。

[地牢原生狀態](../native-rog-state.md)補Get／Reset／Refresh／Restart／EventPay／End六種成功response，兩配置共12次原writer／parser往返與12對assignment重播、2個狀態置換及10個負例，5項測試通過。完整Card池、六份保存Deck與目前編隊依原getter查詢；六Deck不是六部署槽。此批零戰鬥，不自行推進樓層或扣命。CommonConfig真Load因未支援pthread_mutex_lock而阻擋，原錯誤保留；模式level／牆HP／cost保持null，未借普通帳號值或假mutex結果補通。

Replay來源另有[八short時間更正](../live-replay-snapshot.md)：weekday與year_day是原生DateTime欄位，並非padding；原JSON parser／writer只表達前六欄，沒有自動推導另外兩欄。18項人工記憶體測試及獨立重跑通過。root稍後的[唯讀實機採集](../../evidence/live-replay-datetime-later-check-20261031.json)讀到八欄，舊六值及明列的遊戲來源欄吻合；這是後採集證據，沒有回填原預測或聲稱歷史兩欄相等。Card+0x3a是真wire欄位，尾+0x3c僅未序列化，亦不再統稱全域無用padding。

三批來源、原失敗、審核及驗收界線見[整合收據](../../evidence/full-model-rog-lifecycle-datetime-20261031.json)。正式129／226／29Unknown／6觀測計數不變；地牢實服與完整模式、全部互動及最終審核仍在進行。

### 2026-10-31接續：地牢初選來源、條件context與裸wire

新增[地牢來源投影](../live-rog-calibration.md)：`initial001/002`與`choice001`仍是空pool；另沿有根RogCardPopupLayer讀到20個候選／7已選／required8，完成初選後`drafted001`才有8張Card14。八張的來源AT／HP、等級／星級已由獨立圖像審核對上，保存Deck仍空，045畫面為0張／8可見槽／統率0/124。本批截止於此，沒有地牢戰鬥、終局、跨層或策略結論；卡包8張不等於已部署8張，兩個未知RogInfo向量也不是popup候選。

[LiveRog cache](../live-rog-snapshot.md)有15項純記憶體測試，[popup](../live-rog-card-choice.md)有7項；之後實機來源另留transport與採集時間，不能把工具mocks說成實機驗收。公開投影不含未知scalar／日期／Card尾欄的值或個別hash，也不含原UID／名字／地址。空或非空cache均沒有被當成功server response的旗標。

[NativeRogContext](../native-rog-context.md)補一條可執行的條件投影：從明示Common50／5與raw進度0，真正載入兩配置的RoleExp並執行原三getter，得到level50、牆HP18800、統率124。5項測試涵蓋兩配置共180列／900個數值、24個人工查詢、4個有源cache投影及checkpoint／未投影讀取拒絕。這不重標先前Common Load失敗或null輸出；完整Load仍未成功，live RoleExp與server等價、部署上限及扣費保持各自未知。此124與045可見cap一致，18800還沒有本批戰鬥HP實測。

新[裸wire Replay](../native-wire-replay.md)保留原JSON未表達的Card3a、BP60、Dialog及八時間欄。v1 run003兩場ordinary人工對局及CP仍綁舊source；v2只補純converter匿名域門檻並另跑4pure，原4檔bytes與收據保留定位。稍後第二場真Replay另產990B匿名derived body，獨立byte解碼完整吻合6+3卡／8short／256B tape；該次沒有initialize或run，沒有真server packet或boss終局校準宣稱，原預測不改。

新[匿名初選模型](../../models/rog-initial-draft-observed-20261031.json)只保存有源公開欄位，`complete_mode=false`且不是完整RogInfo fixture。整合收據見[地牢／wire接續](../../evidence/full-model-rog-live-wire-20261031.json)。正式129／226／29Unknown／6觀測保持不變，完整模式與A至H驗收門檻未降低。

### 2026-10-31接續：地牢空槽修正與前戰bridge

UI056顯示「陣容保存成功」、無兵法及119/124。原v1在`deck001`因合法空槽0回傳`deck_identifier_outside_proven_domain`，沒有state；此失敗及已正式保存的v1原檔／收據保留。原生Rog編輯器會保留八格向量中的0，只有全0才縮成空向量；[快照v2](../live-rog-snapshot-v2.md)因此新增有源0域及位置投影，負數／large64仍拒。19項mock通過，原17加新增10個函數bytes皆在雙讀fence內。

根代理以v2重新取得`deckv2001`，152次／48638B唯讀、helper已驗且關閉；pool仍為八張，current Deck原值為`[49,4,41,106,52,206,7,0]`、strategy0／turn0。[NativeRogStateV2](../native-rog-state-v2.md)保留原卡位，原getter回傳壓縮後的七張Card；兩配置四種卡位格共八次原RogGet往返及八對query checkpoint通過，沒有重標v1六種response原測試。

另以這份已保存來源完成[匿名衍生fixture bridge](../../evidence/rog-deckv2-real-bridge-20261031.json)：完整必要unknown只在私有outputs中傳入原writer／parser、assignment與getter；成本直接取已assignment狀態的原生七卡vector，得到119，與該次UI約束吻合。沒有把衍生body說成攔截server封包，沒有公開unknown值／個別hash，wire60也不冒稱live64尾部全等。原生context的v1 sourcebinding與條件範圍不自動擴到v2。

本批[整合收據](../../evidence/full-model-rog-zero-slot-20261031.json)只到保存編隊與前戰bridge；不含本次地牢戰鬥、scene診斷或posthoc，不建立manual holdout或完整模式通過結論。正式129／226／29Unknown／6觀測、`complete_mode=false`及server等價未知均不變。

### 2026-10-31接續：第一場地牢事後校準

[第一場實服地牢](../live-rog-stage001-posthoc.md)已取得7張玩家／8張敵卡、256B亂數帶及原始兵法來源。原定先切手動再固定預測的計畫未能執行：未裝兵法的畫面僅有x2／跳過，場面快照另以scene graph的`invalid_pointer`拒絕。預註冊保持原樣，沒有完整輸入gate或forecast產物，預熱worker後來依原15分鐘上限失敗；不把這次當保留驗證成功。

後續明示事後運算，保留玩家無兵法、敵方兵法1／Lv60／gate4，未改Card、tape或command。原生582步終局及checkpoint重播的完整暴露trace／四組觀測／離線終局decoder一致；錄影原幀顯示UI13、玩家「失敗」、城牆0／7584，以及六張場上卡的12個AT／HP數字和位置，均吻合。這是有限可見約束；沒有live完整terminal、逐事件、RNG／狀態／佇列或maxHP驗證。max80僅依該ELF成功Rog路徑的新Logic constructor，實機上限未讀成功，保持條件限制。

[結算路由](../native-rog-end-route.md)另證正常Rog敗北仍可送End，非零aux路由另有跳過分支。後採原值15／0、回頁及重新進場的相等公開cache均不證明第一戰當時路由、封包或server未改；跨層、命數與結算更新保持Unknown。此批原生與影像由不同代理審核，錄影完整解碼退出0但有DTS警告，原失敗、時間與媒體均保留。完整版本見[整合收據](../../evidence/full-model-rog-stage001-calibration-integration-20261031.json)，正式data計數及全模型未完成狀態不變。

### 2026-10-31接續：法術免疫、零傷與反彈

[法術機制回歸](../native-magic-damage.md)補上真配置Skill764／Prototype60的1200法傷、574／230免疫、513與595／233固定減傷，以及701／232百分比反彈。兩配置各5場真技能caller對局，加原包1組checkpoint，共12次完整原生終點；另6次同額1200直接API分層，4項測試通過。觀測器只讀，Card220原恐襲／假死／自爆完整保留，沒有把低層入口可通替代真caller成功。

免疫在gate擋下後沒有232受法傷callback；減至0仍排入type1暫存、接收0並進入232.exec，但不產生反彈傷害。減800後實扣400，再由原生float32百分比路徑反彈divine180。配置1019的divine1500對實裝230／232跳過法傷入口與callback；本批沒有1019對233的配置案例，233繞過只有原始分流的靜態支持，兩種caller傷害也不同。

首輪事件窗口誤包含保留恐襲的其它法傷，原失敗及十份raw完整保留；通過的run002仍綁原測試來源。現測試檔只更正一則技能名註解，AST含常數全等，沒有重標為新source跑過原生。公開first-chain只省一種控制marker，generic incoming對233不是傷害入參，原始觀測及欄位語義分開保存。

[本批整合收據](../../evidence/full-model-magic-integration-20261031.json)保留四份機制檔原hash、兩次peer文字／schema澄清及凍結來源。230非空清單、231閃避、331吸收、240／340／334交互、致死／假死／反彈迴圈、機率及全部取整域仍未驗；完整E／F及實服校準不因此通過。正式129來源／226斷言／29Unknown／6觀測不變，未進入配隊推薦。

### 2026-11-01第六族神速與查詢：推進C至6／125及H，整體0／8不變

[62神速](../native-prototype62-haste.md)原包45／快取46個選定SkillID經12條完整獨立審核接受；24新主對局＋2完整config checkpoint與舊16API／16CP／4自然終局分期。101嚴格counter>1、202只減一次99998後嚴格>2，與空手牌提前返回分開；不能把初始99999說成一定首次施放。65真臨時owner及刪除、100依來源模板原生重建與Summon不重播均保留來源；「附身」仍無精確ID，不猜別名。修正空手牌的錯oracle只重驗保存結果，沒有重跑原矩陣。

同一registry追加typed62，保留原五族24087B完整前綴及未改通用facade；binding-v5精確綁不可變v6，current鏡像同批更新。6303在原包是實際Proto60，該版不接受成62；6302兩版原參數亦不混。原包178／快取181、119個其他Unknown與29正式Unknown／9原生子條款／取得v8／舊327持有來源分域。新正式18pure、6答3拒CLI、兩版各3 fresh入口通；007只是limits兩文字的後繼，00618pure／13CLI／20fresh保留原時期。見[原子整合收據](../../evidence/full-model-prototype62-query6-integration-v2-20261101.json)。B主0／972、0／20及給定response的client6／20不變，本批無新實服、UI或帳號動作。

### 2026-11-01當次玩家輸入與查詢：推進B與H，主producer仍0／972、0／20

[338輸入模型](../player-current-input-model.md)將當次完整匿名Card14依真UID／64B對應到原327出生來源，加上11新增原14JSON／normal false出生及整份11 CP。共同12欄、完整14及getMaxLevel的338是來源綁定、混合時期，沒有重跑327；ATBase／HPBase及本批出生CP只新11，缺欄不以其他數值補。原327模型及其原生結果原樣保存。另公開同窗338Card14／111正ID InscriptionInfo／raw0一筆的匿名庫存字典，不等於111件或可裝技能。

真成本函數逐338張＋整份338 CP與先凍期望完全相等，必要171 Card.cost／94銘文rare與所選XML及native欄逐值吻合；Common48B及初始化guard是實收匯入，沒有呼Common ctor／fullLoad、套XML L9或以BSS0充來源。樣本187張帶銘文只rare1–6、零Rune，沒有新增rare7–9／Rune／507原API覆蓋。早期末筆超時接受缺口在實跑前修正，原反例及v1／v2保留。

[統一查詢](../observed-player-input-query.md)以單一應用composition加入純provider，六族完整ref／37551B Domain／83e2 facade與舊327來源維持。新增player_constraints standard及卡牌旁列observed_current_cost，每instance依manifest必要欄判定；原API只執行快取profile，原包只匹配必要欄不冒新實跑。23 formal pure／6答5拒CLI／兩版共6 fresh入口通，私有父目錄read前與矛盾proof／327全14對應守門均經獨立反例修正，0重原生矩陣。見[整合收據](../../evidence/full-model-current-player-input-integration-20261101.json)。來源／原API／CP／純衍生／查詢分期，player_legal=null；六族6／125、9原生子條款、29正式Unknown、A–H0／8、B主0／972與0／20、client6／20不升。下一優先回到具體關卡／魔王producer輸入，避免以玩家或C子域替代主缺口。


### 2026-11-01 B黑箱契約批：推進B的可驗收終點，未增加通過分子

依監工#4修訂先前需要server內部來源的單一計量。新增[可達終點與採集順序](../native-encounter-blackbox.md)及正式[契約v1](../../models/encounter-blackbox-contract-20261101-v1.json)，將逐關事前來源預測、群規則推廣、給定response接收端及server內部來源分列。直接XML獨立審核1951個適用variant，確認runtime972＋20與原包939＋20；25個runtime群及72提出樣本是來源分層，沒有72次開戰授權。Story0 training／1、2 producer保留先固定；舊UI／leveling暴露及3AP當次報價明示，尚無實付或新對局。

原跨版48群草稿、兩個來源假設失敗及精確來源epochs保留；supervisor內容與原識別媒體不發布。這批使B有可達測試標準，不以更名增加通過數：逐關0／972、0／20，群推廣0／972、0／20，接受群0／25，原server0／972、0／20與client6／20；完整族6／125、A–H0／8、9項原生子條款及29正式Unknown維持。下一步先單次training0真來源，再凍結保留關預測；C40新原生結果另批審核。

### 2026-11-01 Story訓練與預測凍結批：推進B驗收前置，通過分子未增加

[正式規則及完整期待](../native-story-pilot-rule.md)只接受兩manifest的Story0／1／2、difficulty ordinal0、route0及外生opaque2；XML來源欄與訓練學得缺省假說分開。Story1、2已在新Start之前固定，原222927B期待及11014B規則exact，沒有看到新response後改值。Story2光環後有效phase0仍null，不能用進場前base取代；其舊UI／leveling曝光不冒完整G未見域。

Story0實收來源經原生ordinary false路徑，main與完整config CP各init＋恰1step；唯一tuple(1,0,1)的全部已解state、7卡39有序技能與raw currentcountry全等，與完整技能內部狀態／isSameCountry不同。002缺identifiers_anonymized歸屬flag在writer前拒絕，003只更正metadata，原失敗及readiness保留。root完成單次訓練後回圖UI剩9／10、報價3AP，淨體力110→108含被動恢復不能推實扣2；未錄完整terminal或explicit勝利面板，不增加G。

正式source／觀測／原結果／獨立peer與程式epochs可查，真正formal-only fresh完成12項純回歸，沒有重跑native。訓練屬in-sample，B逐關0／972、0／20，群推廣0／972、0／20，接受群0／25、原server軸與client6／20不變。C7／125、A–H0／8與9原生子條款／29正式Unknown不升。下一步才採固定保留1／2並逐欄驗收；群推廣仍須覆蓋來源、數值、缺省及覆寫分支。

### 2026-11-01保留關算法補充：固定B驗收流程，尚未新增對局

[來源epochs及獨立readiness](../../evidence/native-story-heldout-prestart-algorithm-20261101.json)在Story1／2新Start之前固定：NPC/BP/兵法/Special均取f3da／310645，actual只白名單外生；raw比較後才原init＋1step和整CP。原Story2 phase0 null不改，條件算法不是literal事前全數值預測。真preStart baseline已見context1與舊Replay0同存，新增enemy-material freshness守門；晚期／torn／缺視圖不填值或搜尋phase。B／cohort／G／server未加，C7／125與A–H0／8保持。

### 2026-11-01 Story1來源與UI初始化：保留原失敗，增加B／D校準子域

[原UI入場流程](../native-story-ui-initialization.md)把Story1的兩項結論分開：25項raw來源預測事前全等，原固定init＋1step卻停(0,0,0)而失敗、未進CP。新源證onWebBattleStart在showDialog之前循環原execTurn直到isExtraCardStarted；v3每pass第2次firstTrue即停，全state／10卡48有序技能／925B body與wholeCP相等。這是源證導出的事後校準，原失敗與其公開狀態衍生／兩份resultpeer同時保留，不回標保留成功。v3的Story2 publicationproof在新Start前必須另證exactmanifest／commit／全文回讀及UTC順序。

原f3da規則／310645 literal與phase0 null不改，未拿實收敵方機制餵回模型或搜尋phase。Story1後續Auto與回圖不當完整G；AP淨0不能當免耗，次數10→9與報價3分開。B逐關／群推廣／接受群／server所有完整分子保持0，C7／125、A–H0／8與9／29不升。

### 2026-11-01 桃園結義逐關來源驗收：B主分子1／972，整體0／8不變

[Story2正式接受](../native-story2-source-acceptance.md)在規則／原UI算法發布及GitHub全文回讀後單次Start。12項raw預測、初始13卡61槽／rawcountry與完整已解state、原getter第5次firstTrue及整份CP全等；獨立peer依黑箱契約8條接受。新增[接受底帳](../../models/encounter-blackbox-acceptance-20261101-v1.json)，僅runtime這一關逐關分子0→1；原result的false／0與Story1事後校準／一步失敗不改。玩家、UID、RNG、時間等來源分開，光環後算法條件性結果不冒literal全部預算。

boss／mode0／20、群推廣0、接受群0／25、server軸0、C7／125、G與A–H0／8不變。實際次數10→9，AP淨−1不冒實扣；UI勝利而terminal聯合fence未建立，不能補G。沒有新增付費、裝備或破壞帳號動作。

### 2026-11-01 忽略防禦完整族及八族查詢：C8／125，整體0／8不變

[334族可讀規格](../native-prototype334-ignore-defenses.md)接受兩manifest各4列，原constructor先寫兩個ignore旗標、被動exec另有狀態寫入；203讀+21，200／206／207讀+22，真2664盾先扣，不能把它說成全面穿盾或所有傷害皆真傷。12個nativeends保留9先驗main、1原錯oracle失敗同raw事後校準與2整CP。NoPassive對ctor／handler、copy65／100／4與原致命type9→346→2886caller分別成文，原2868錯期待及真source前後時期不改。

正式schema與其他124族保持，immutable-v8及mutable逐bytes相同，總253／256、聯集256、其他117仍未提升。統一Domain只追加334，舊C7完整50961B前綴、App／facade／成本provider不變；readable-v7／outer-player-v3綁正式來源。真正formal18＋23回歸已通，原新測試錯把Unknown當缺key的兩失敗保留後修正；fresh舊同錯期待也保留，後繼只重用已通41，再完成兩fresh／各6問與13CLI（10答3拒），0VM／ignored讀取。原outer-v2須拒新Domain完整hash，歷史C7比較依readable-v6及原成本DATAprovider。

本批C完整族+1，原生矩陣不重跑；B仍逐關1／972、boss0／20、群0／25，G、A–H0／8、9原生子條款及29正式Unknown不升。見[整合收據](../../evidence/full-model-prototype334-query8-integration-20261101.json)。

### 2026-11-01 使用者取得範圍與卡魂：B／H來源定義收斂，整體0／8不變

使用者直接確認寶庫即幻境寶庫，取消另尋獨立入口；[卡包與卡魂](../saturday-card-souls.md)將指定免費來源（幻境＋勢力）、一般450對照、勢力500十連及V6活動2888分列，金券排除本次支出但歷史非獨占證不刪。一般／勢力同40魂，V6另14魂且無交集；整卡相對普通差25／21、相對勢力差四／反向29另列。卡魂不是整卡／滿星，未填server概率、合成需求或10個未比較目標強度；原四卡條件評級、量化v8與目前Query8來源不改。新研究範圍層尚未綁查詢，沒有新遊戲／native／query／購買。C8／125、B逐關1／972／boss0／20／群0及G、A–H0／8均不增加。

### 2026-11-01 Story3／4規範事前發布：B保留採集準備，主分子保持1／972

[人公將軍／地公將軍](../native-story34-source-plan.md)固定新3／4 ordinal0及完整雙manifest期待；發布獨立source rule與原firstTrue循環／180秒含CP守門。16pure與真正readiness通，未開新Start／實際VM。root只讀Story3當頁3AP／10次及context0/3/0/2，舊Replay仍Story2；Story4 cost／opaque仍Unknown。各自須新manifest發布全文回讀先於單Start，保producerheldout與舊UI曝光之別。兩case不可推成472群通過，原B1／972、boss0／20／群0、C8／125、G與A–H0／8保持。

### 2026-11-01 閃避完整族與九族查詢：C9／125

[203閃避](../native-prototype203-dodge.md)在incoming同步onTrigger先決定擋下，稍後12B exec只補顯示旗標。signed RNG比較與NoPassive、攻擊者+21、真正護盾／callback順序分開；兩版28／27列完整語義經獨立接受。14ends分11先驗main、1原oracle失敗同raw事後校準、2整CP；原334控制另計，不重標或補無效空效果。

新immutable-v9僅203/counts/update203改變，其他124族及schema不動。統一Domain追加203、完整C8的64565B前綴保持；真正發現共用facade把runtime ledger27與跨版union28誤比的bug，依manifest核ledger scope、同版碰撞與當版dispatch。6300原包203接受／快取93 Unknown，聯集284與281／283分開，並加3個真registry反例。App／成本provider與338、v8取得來源保持。

實際80項current測試為formal002的18＋18＋21與formal003的23，原六個constructor失敗及cost舊hash一敗保留；只補當期hash fixture後重23。兩fresh各6問有動態禁VM／ignored讀取守門；13個真module CLI無注入file-open audit，10答3拒逐raw經另一代理核完整bytes。CLI最末host相對__file__路徑ValueError保留，採用獨立saved彙整，不冒原runner成功或重13。見[整合](../../evidence/full-model-prototype203-query9-integration-20261101.json)。B正式仍1／972、boss0／20、群0與G／A–H0／8，9子條款／29Unknown不升。

### 2026-11-01 Story3／4兩個事前來源接受：B逐關3／972

[新兩關接受](../native-story34-source-acceptance.md)依5c59e13發布與GitHub全文回讀後才各單Start，事前固定38raw比較、兩版source與原UI firstTrue循環。兩關各8卡42有序技能槽、每pass1exec、910B匿名body回查與整configCP全等；真正actual來源／結果及可攜提升由不同審核保存。只計runtime指定Story3／4 ordinal0，原Story2不重跑，Story1原失敗／事後校準不改。

新[接受底帳v2](../../models/encounter-blackbox-acceptance-20261101-v2.json)為3／972、boss0／20；原v1及Story3-only未發布候選保時期。Story4 preStart Battle observer超節點預算仍保失敗，只有原frozen binder要求的Replay/context pair完整；root漏state的host錯誤在任何save/ADB/Start前，修key後唯一Start，沒有調source預算或重baseline。兩關報價3AP、次數10→9、各XP+282；AP淨+1／−2含恢復，實扣null。原false/0、peer誤label與純metadata更正保留，不把root看圖紀錄當審者直接看媒體。

此批0新VM／戰鬥／UI／query；採用原已保存1main1CP各一關。C9／125及281／283／聯284、server0／972與0／20、client6／20、群0／25、G與A–H0／8、9子條款／29Unknown不變；472同shape群的Victory／兵法／裝備等分支仍不足以整群推廣。下一步轉boss／mode來源覆寫與有限95機制，見[整合收據](../../evidence/full-model-story34-source-acceptance-integration-20261101.json)。

### 2026-11-01 魔王當頁快取與normal回合限制

[一次唯讀來源](../native-daily-boss-cache-source.md)已找到活動離屏的魔王入侵tab，實讀唯一有根DailyBossLayer cached ID1000／limit40與normal12有序ID逐列40。4016次／58066B、754節點、全部data二讀及code前後hash相同，helper關閉；獨立saved審核沒有重capture或直接看私人圖。

當頁活動尚未開始、試打／挑戰灰，未開新戰或支出。cached可能是next，active／callback-time／server selector仍Unknown；80僅原callback正常取所觀察normal列時的條件推導，非liveLogic讀值，也不消除mode／兵法gate／敵方finalCard與tuple需求。本批只補B的必要來源字段，逐關3／972、boss0／20、群0／25、C9／125及G／A–H0／8保持，後續另查軍團頁，見[整合](../../evidence/full-model-daily-boss-cache-source-integration-20261101.json)。

### 2026-11-01 軍團邪神當頁快取與guild兩列

[Guild一次唯讀來源](../native-guild-boss-cache-source.md)取得cached1101／40及guild第二vector的1100／1101逐40，719節點、3820讀／55698B、雙讀與code前後一致，helper閉合。獨立來源READY、實際saved及提升metadata審核分期；原作者16pure及獨立16pure各留原時期，這批不重跑。

真GuildLayer／GOT／cache偏移另有完整來源，不沿Daily猜；UI走GuildConfig選取／guild表，原戰鬥callback另有normal來源，故不從UI cache推active／callback／server ID或80。只補必要欄位；當頁未開放挑戰／試打，無新戰或支出。B逐關3／972、boss0／20、群0／25、C9／125、G／A–H0／8及query不變，後續真開戰仍須mode／tuple／BP／Card／兵法／RNG等投影，見[整合](../../evidence/full-model-guild-boss-cache-source-integration-20261101.json)。

### 2026-11-01輪替離線入口：推進B／H條件可模擬1→3／14

兩源route77項與正常v5來源／host191項獨審通過，84既有host＋新29、max180補充16與CLI6分域。兩新場各main＋完整coldCP，已知王傷34347與8082；曹植另有真曹操光環+1400，生命淨差6682不當傷害。完整輸入、曲線、估分與[本機raw索引](../../evidence/boss-rotation-preservation-20261101.json)保存，沒有新增實戰／登入／ADB／CU。C仍10／125、正式0／14、A–H0／8及server公式Unknown不變。

[覆蓋表](../boss-focus-prototype-coverage.md)分清338實例／171CardID、102持有族與runtime union109／packaged108／跨版111；完整10族與九技／155等selected條款獨立。下一機制源規格優先P235，再從P43成長組件選擇可驗因果。新Begin只保設計；大raw不再放Git，原件與失敗本機保全，依[2MiB政策](../research-evidence-storage.md)執行。
