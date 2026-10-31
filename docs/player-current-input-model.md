# 當次338卡：來源、出生與成本模型

2026-11-01。以同窗匿名卡牌、真實Common成本欄及普通牌組UI限制，接回固定配置下的原生初始化與成本函數。這批完成玩家輸入的指定子域；全遊戲與布陣合法性仍未驗收。

[338卡模型](../models/owned-roster-current-frozen-profile-20261101.json)保留每卡當次完整Card14、原生結果及來源時期；[同窗庫存](../evidence/live-player-current-main-inventory-20261101.json)另列原始InscriptionInfo記錄。[成本／玩家限制查詢](observed-player-input-query.md)提供統一入口，原327持有模型及其出生結果原樣保存。

| 子域 | 本批結果 | 界線 |
| --- | --- | --- |
| 同窗來源 | 338卡、Common的9＋3個i32、三個UI限制；1,645個區段二讀一致 | 2026-11-01 05:19:44–05:20:01臺灣時間；非原子快照，不保證查詢當下仍相同 |
| 身分與舊結果 | 以私有UID和完整64B獨立核對，原327卡全未改、另有11張新增 | 公開只有匿名對應，不按相同CardID或ordinal猜配 |
| 普通出生 | 共同12個欄位、完整Card14與getMaxLevel的來源綁定涵蓋338：327沿用相同輸入的舊結果，11新增實跑 | 固定快取profile；不是重新執行338張，也不是當次全部活躍配置驗證 |
| 新11延伸欄 | 11張另驗ATBase、HPBase與false模式入口；完整11張checkpoint重播一致 | 舊327未保存的基礎AT／HP欄位與本批出生CP保持缺口，不以AT／HP代填 |
| 成本 | 真正getCost逐338張及整份338張checkpoint皆與先凍結期望值一致 | 171個Card.cost、94個銘文rare；187張帶銘文僅rare1–6，沒有新增Rune／507或rare7–9原API覆蓋 |
| 銘文記錄 | 111個非零ID記錄及原count，raw0一筆分開保存 | 不是111件物品或111個可裝技能，不證完整Rune庫存及裝備消耗規則 |

新11張為CardID7王異兩張、100夏侯惇四張、121張寶五張，皆Lv1／1星／evolve0、無已裝銘文／符文／造型。原生回查的AT／HP分別為215／975、180／870、150／770，getMaxLevel皆20；完整有序技能向量保存在結果，沒有把建構成功當效果已全部驗證。

## 成本與限制的解讀

實收銘文成本陣列為`[0,0,1,1,2,2,3,3,0]`，符文陣列為`[0,0,1]`。第九槽的0是本窗讀值，沒有套Common XML的L9=4，也沒有用未初始化BSS代替來源；這次卡牌樣本未走到第九槽或符文分支。

成本按原有號32位順序加減，保留負值／wrap語義。它是卡牌統率成本；166是當次普通牌組成本上限，8是布陣UI槽位原值，7是繼續升階UI閾值。這些值不代表貨幣、同時場上容量或卡牌硬等級上限，也不能將整個卡庫成本加總當成一副牌組。

`card <CardID>`保留原配置／技能／舊327來源，旁列獨立`observed_current_cost`；`player_constraints standard`讀同窗普通限制。兩份配置的必要成本欄可逐實例比對，但原成本API只在快取profile執行；原包不冒稱另有實跑。338出生模型另外保留混合時期來源，不覆寫原327的歷史。

```powershell
python -m sanguo.query player_constraints standard
python -m sanguo.query card 7
```

## 證據與未完範圍

[當次來源](../evidence/live-player-current-cost-and-ui-limits-20261101.json)、[338成本原API](../evidence/native-player-current-cost-api-0433-20261101.json)與[獨立審核](../evidence/native-player-current-cost-result-review-20261101.json)，以及[真身分對應](../evidence/live-owned-current327-to338-20261101.json)／[審核](../evidence/live-owned-current327-to338-review-20261101.json)、[新增11出生](../evidence/native-owned-added11-initialization-20261101.json)／[審核](../evidence/native-owned-added11-result-review-20261101.json)各自保存。原生使用凍結ELF與快取manifest；來源讀取、純衍生、原API、checkpoint及查詢可攜性分別計數。

原成本worker末筆逾時接受漏洞已在實跑前由獨立反例發現並修正；v1原件保留，v2以180秒接受決策守門通過。查詢另補私有父目錄的read前拒絕及矛盾proof／身分欄守門，原反例保留，沒有因此重跑原API。

本批沒有遊戲UI操作、卡牌／既有銘文變更或真金付款。`player_legal`維持null；session、當次全部配置fresh、完整養成／裝備／模式／server接受與逐事件實服校準仍未閉合。B主producer仍為0／972、0／20，給定完整response的client context另為6／20；完整A–H仍0／8，六個已接受技能族與29項正式Unknown不變。
