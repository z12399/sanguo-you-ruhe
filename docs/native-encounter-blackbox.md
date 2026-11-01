# B層：可觀測的關卡生成驗收

2026-11-01採用[黑箱驗收契約v1](../models/encounter-blackbox-contract-20261101-v1.json)。原契約B要求正確的卡牌實例、敵方覆寫優先序及未知拒絕；取得伺服器原始碼不是這項驗收的前提。目前沒有提供server生成程式，只能對有來源的輸入與實際輸出建立、驗證規則。這次修訂沒有新增通過的關卡或整體門檻。本文來源截點為Story training開戰之前；後續實際採集另批記錄。

| 計量 | legacy | boss／mode | 意義 |
| --- | ---: | ---: | --- |
| 逐關來源預測驗收 | 0／972 | 0／20 | 先凍結來源規則，再與同事件實收combat投影逐欄比較 |
| 群規則推廣 | 0／972 | 0／20 | 通過事先固定保留樣本與來源分支審核後，另記經驗性推廣範圍 |
| 原server內部實作軸 | 0／972 | 0／20 | 尚無server來源；保留歷史口徑，獨立於可觀測驗收 |
| 給定完整response的client context | 不屬此分母 | 6／20 | 原六個軍團副本接收端，不代表來源預測成功 |

來源語法分層共25群，已接受群規則0／25。逐關、群推廣、接收端與server軸不相加。正式29項Unknown及9項有界`native_confirmed`子條款維持，A–H仍0／8。

## 要預測及保留哪些欄位

每次保留驗收前，凍結指定manifest、request／context、規則與期待值，並逐欄列出「模型預測」「有源外生輸入」「未知／阻擋」。預測包含敵卡數量與牌序、level／star／evolve／exp／bless／lucky／銘文／符文／skin、出生AT／HP及基礎值、有序完整技能、城牆、兵法與gate、模式覆寫、SpecialInfo及回合上限。

實際RNG帶及位置、匿名UID關係與0、原始時間及仍未知的opaque欄位可以作明示外生來源；它們不算預測server的亂數、身分或日曆算法。false出生路由未消費的raw浮點欄仍保存原bits，不因此推定true路由也不消費。缺少必要輸入保持阻擋，不補rune0、HP0或任意80。

實收initial Replay是原client保存的post-response投影，須另證同場、新舊來源與穩定讀取；不冒稱攔截到完整封包。它可以在快戰結束後仍存在，不強求time0或手動暫停。把已收到的敵Card再餵原parser、得到相同值，只證接收端自洽，不能計來源預測命中。training用來調整規則的吻合是樣本內結果，不回標成事前預測或保留驗收。

## 分母、版本及來源群

[逐列來源表](../models/encounter-blackbox-cohorts-20261101-v1.json)保存992個當次來源身分、兩版原始XML與適用性，沒有把不同版本混成一份規則。

| 來源member | runtime候選 | 原包對照 |
| --- | ---: | ---: |
| LevelInfo：Story／Difficulty | 552 | 552 |
| RogInfo | 86 | 82 |
| SmashInfo | 89 | 69 |
| TowerInfo | 92 | 92 |
| ExpeditionInfo | 153 | 144 |
| SpecialBossLevelInfo | 12 | 12 |
| GuildBossLevelInfo | 2 | 2 |
| GuildInstanceLevelInfo | 6 | 6 |

主分母是runtime候選的972＋20；原包為939＋20，33個缺列逐筆標示，不能拿更新快取補進原包。兩版各19個Vip及1個FirstBattle另列，不加入這992。

25群按來源member及RandomCard、巢狀Inscription、明示rune、SpecialInfo、HP字面0五種語法分支切分。這是驗證分層，尚未證明同群使用完全相同的server算法。推廣前仍須審核該群全部缺省、數值及覆寫分支；兩個樣本成功不能直接推成普遍定理。隨機卡／銘文的一次結果落在候選集合，也不驗證其機率分布。

## 第一個採集切口

已先固定[Story三例](../evidence/b-blackbox-20261101/story-pilot-prereg001.json)：training為Story0／Difficulty零基ordinal0「初入三國」；保留producer輸出為Story1／ordinal0「黃巾作亂」、Story2／ordinal0「桃園結義」。先用training建模、凍結完整規則與兩關期待值，再採保留來源，不能看到結果後換關或調整期待值。

[歷史暴露說明](../evidence/b-blackbox-20261101/story-exposure003.json)明列：Story1／2以前已有詳情頁或升級用戰鬥暴露。因此這裡的heldout只指其post-response producer輸出未用來調整本次B規則，不能稱為歷來未見或完整G保留對局。若發現相反的既有fitting證據，必須撤銷這項身分，保留原分割與失敗。

分割後只查看training0。[當次UI報價](../evidence/b-blackbox-20261101/story-training0-cost-offer001.json)顯示簡單、10／10次、體力110／110、消耗3AP；預計扣1次尚未實測，未顯示元寶要求也沒有寫成已證零費用。目前只有導航，沒有新增開戰、掃蕩、購買或裝備操作。每場採集另記前後實扣；採集失敗不自動再開一場。

[完整提出清單](../models/encounter-blackbox-collection-plan-20261101-v1.json)有25個training與47個heldout位置。它是後續清單，沒有批准一口氣進行72場；其他群的現行可達性、次數、AP及元寶費用仍是具體null，XML的ap／chance／unlock只是配置提示。帳號限制維持不分解卡牌、不改動既有銘文、不真金付款。

原始48個跨版本群／110樣本草稿及失敗均保留，現在的驗收群只屬runtime候選。獨立root[XML審核](../evidence/b-blackbox-20261101/root-XML-review002.json)直接讀manifest指定實際路徑與XML，核對1951個適用variant；[接續審核](../evidence/b-blackbox-20261101/root-group-review003.json)確認所有逐列來源值不變，只有runtime分群與必要bless／lucky欄補齊。沒有重跑原生矩陣。被引用的原草稿仍保留原status與路徑，正式採用狀態及精確來源映射以契約v1為準；監工收件匣及私人原圖留本機。

## 後繼：Story訓練來源與期待正式固定

[Story0規則](native-story-pilot-rule.md)已接實收初始來源，原初始化恰一步及整份CP的已解state／7卡39技能全等；仍屬training in-sample。Story1／2兩manifest的[完整期待](../models/story-pilot-heldout-expectations-20261101-v1.json)原bytes保留；新Start必須在GitHub推送及回讀確認之後。這批尚未採新保留response，不計逐關、群推廣、server或G分子。光環後有效值未知、舊UI曝光及真正消費區分詳見規則文件。

## 後繼時期：Story2事前算法逐關接受（2026-11-01）

前段尚未Start／完整分子0是該時期狀態；該批[桃園結義接受](native-story2-source-acceptance.md)已完成發布、單Start、採集及獨立完整審核，黑箱逐關於該批為1／972、0／20；接受群0／25及群推廣0。Story1原一步失敗／事後校準不改，原result provisional false／0由新接受底帳另立判定。模型條件性初始投影與完整G／server來源分開；C7／125、A–H0／8、9原生子條款及29正式Unknown不變。

## 最新後繼：Story3／4逐關3／972

[兩關新接受](native-story34-source-acceptance.md)按事先發布的新manifest／雙版期待及原UI循環，在單Start後各完成source／初始化／整CP，採用[底帳v2](../models/encounter-blackbox-acceptance-20261101-v2.json)的3／972。不是將兩個簡單案例推成472關：群0／25、群推廣0、boss0／20、server軸及G不升；原source失敗、單位成本Unknown與事後UI分開。
