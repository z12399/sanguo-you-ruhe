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
| `coverage` | 全域正式0／14、條件14／14與本目標狀態；多隊案例不重複計目標。 |
| `input_gaps` | 帶來源選取位置的具體缺口；正式輸入、條件運算與積分校準分軸。 |
| `cases` | 情境、原持有卡順序、成本、D(t)、假設、條件估分及原執行epoch。完整六卡、兩／三卡片段、來源分析及未執行輸入分開。 |
| `current_entrypoint` | 現行CLI綁定檔路徑與宣告該路徑的service原碼；案例保留自己原先的執行版本。 |
| `current_decision` | 有正式來源的現行研究決策，例如韓當線止損；舊案例的「下一步」保留歷史時點。 |

已聯結10個歷史案例，包含1100原六卡／法正／偷攻兩卡／賈詡三卡／反制來源分析、1101訓練基準與三個主線比較，以及1015六卡。D(t)與數值直接選取原檔；CSV僅做明示欄位適配，不重算傷害。已知王量維持原`settled_candidate`範圍，server gross與分數仍Unknown。

## 11個新增情境

SpecialBoss 1000–1005、1010–1014已各完成正常CLI main＋完整coldCP與獨立審核，[逐王基準](boss-target-native-results.md)列出傷害曲線、條件估分與範圍。**條件可模擬14／14**。原21案（含11個prepared時點）逐欄保留，再追加11個`reviewed_main_full_CP`案例；原未執行案仍為null，不能用新結果回寫歷史。

```powershell
python -m sanguo.guild_boss check --scenario models/boss-rotation-special1005-scenario-20261102-v2.json
```

1005沿原配置保留三卡：592等級120、1等級200、136等級200／四星。1003／1013原敵向量為`[68,597]`，主王索引為1；1010主王為583，圖示582不作身分來源。向量索引、實際場上position與原王物件身分各自保存。動態召喚由原引擎執行，沒有把計分用SpecialCard列表預插到敵方初始隊伍。

Card14未觀測欄位、BP／策略gate、XML baseHP選作合成response值、有限RNG、時鐘、Auto與回合輸入均保留逐組歸因。合成response值不表示現在伺服器共享HP；輸入中的80 native turn是明示上限，不保證打滿UI40。新情境的來源覆寫及實服合法性仍未驗。

## 新增兩個完整隊機制案例

1005新增[加攻／借攻A與B1](saturday1005-growth-export.md)：兩場各main＋完整coldCP、獨審與根採納均通過，但機制及性能判準為負結果。王本體已知候選分別866與3266，沒有借用同目標舊基準的8653或BASE筆數；控制隊的not-applicable也不改成A的Boolean。直接donor／早期queued producer保持Unknown。

原32案例與整份台帳v3不改，透過[已審機制批次registry](../models/boss-target-mechanism-extensions-20261102-v1.json)追加為34案例。每批有自己的事前計畫、peer、根採納及原執行binding；增加隊伍不增加14目標分子。查詢只讀正式小結果包，重建原summary、曲線／CSV、估分、假設、scenario與完整請求後逐bytes／SHA核對，不實讀ignored原串流。

## 來源層與重現

[target binding-v3](../models/boss-target-query-binding-20261102-v3.json)精確綁定provider、獨立機制guard、索引及原ApplicationQuery契約；[target index-v3](../models/boss-target-query-index-20261102-v3.json)聯結正式原檔。base-v2原32案例仍先走完整原11場／v7接受守門，再由獨立registry守門追加機制批次，不能由manifest自行授權。原ApplicationQuery八個來源不變。[台帳v3](../models/boss-focus-conditional-ledger-20261102-v3.json)仍為同一份完整原件，條件14／14、正式0／14與C11不增。正式data catalog仍有18＋11項Unknown規則，沒有因索引建好而升格。

正常戰鬥入口使用[boss-v9](../models/boss-rotation-cli-binding-v9.json)，精確回查222來源路徑，保留原v8的209路徑及更早來源epoch。11場基準仍標原v7、A／B1仍標原v8，current入口則由v9 service原碼宣告；索引沒有回綁current boss blob形成雜湊環。v5／v6及既有案例原件保留。新綁定若有任一來源雜湊改變會拒絕，不跳過守門；原始大型結果、失敗版本及本機保存索引各留其原時點。

本批新增11main＋11coldCP；沒有新增實戰。公開保存包的pending_review保留包裝時點，當前接受由精確根採納與peer共同綁定。若某情境沒有原王BASE交易，查詢保留Unknown/null而不補0；本批11場皆有BASE，empty分支另有純軟體拒絕測試，尚非自然實測。執行方式見[離線CLI](boss-rotation-offline.md)，實服限定缺口見[校準邊界](guild-boss1101-live-gaps.md)。


[14個既有基準的終局診斷](boss-baseline-bottlenecks.md)與[採集缺口](boss-target-live-gaps.md)提供原case的只讀分析；基準選樣、34案例、既有D(t)及本查詢schema沒有改動。新診斷不增加正式0／14、條件14／14或完整族分子。
