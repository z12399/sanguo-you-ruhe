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
