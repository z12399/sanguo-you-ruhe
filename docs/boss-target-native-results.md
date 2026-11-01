# 11個魔王情境的原生終局與條件傷害

Google國際0.43.3／102、凍結原庫31ee與runtime快取候選。SpecialBoss 1000–1005、1010–1014已各完成1次正常CLI main與1次完整coldCP，共22個終局；完整gzip、解壓內容與八個保存語義域逐值相同。沒有比較全部guest RAM。全程離線，沒有登入、ADB、Computer Use、挑戰次數或帳號資源改動。

加上既有軍團1100／1101與週六1015，**條件可模擬14／14**。每個目標只計一個指定情境；正式實服輸入仍0／14、完整可讀規格C11／125、A–H整體0／8。原生可執行、理解全部技能與實服等價各有自己的驗收。

## 同一持有六卡的基準

11場均用原六個匿名持有實例、原裝備與牌序，成本123。下表「王已知量」是原王BASE交易的`known_settled_candidate_subtotal`，本批各案也與已知正回傳小計相同；不是認證gross。估分只投影「無加成、100傷1分」及逐筆／總量取整假說，沒有由實測反推倍率，也不是伺服器分數的上下界。各王輸入不同，這不是跨王的配隊排名。

| 配置ID | 原王CardID／原向量索引 | 終局UI回合 | 王已知量 | 條件估分 |
| --- | --- | ---: | ---: | --- |
| 1000 | 582／0 | 40 | 149711 | 1421–1497 |
| 1001 | 596／0 | 14 | 5600 | 56–56 |
| 1002 | 595／0 | 19 | 24305 | 240–243 |
| 1003 | 597／1 | 10 | 7731 | 75–77 |
| 1004 | 598／0 | 11 | 45127 | 447–451 |
| 1005 | 592／0 | 14 | 8653 | 85–86 |
| 1010 | 583／0 | 40 | 125180 | 1187–1251 |
| 1011 | 596／0 | 15 | 14200 | 142–142 |
| 1012 | 595／0 | 14 | 13341 | 133–133 |
| 1013 | 597／1 | 9 | 1854 | 17–18 |
| 1014 | 598／0 | 10 | 44808 | 442–448 |

1005保留原592 Lv120五星、1 Lv200五星、136 Lv200四星，與舊1015情境分開。1003／1013的原王597在原始敵向量索引1，68是護衛；其後同ID召喚物各自建生命週期，不併入原王。1010的王為583，圖示582不能代替CardID。原卡向量索引與戰鬥中的position分開。

有回血或上限變動時，HP首尾淨差與逐筆傷害不同；例如1005已知量8653、原王區間淨減6253，正HP寫入2400也不能全部命名為治療。完整逐回合曲線、原始量域與假設由target入口選取原件。

## 重跑與查詢

只讀查詢：`python -m sanguo.query target 1005`。新案例保留原執行v7；目前入口為v8，僅更新查詢、來源與接受索引，沒有更寫原生戰鬥效果。原包與快取分版本顯示，這批快取結果不外推原包。

```powershell
$env:PYTHONPATH = 'src;outputs/native-oracle-deps'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.guild_boss run --scenario models/boss-rotation-special1005-scenario-20261102-v2.json --lineup card47 card260 card192 card194 card190 card214 --out outputs/special1005-new-run --library '<本機原始libMyGame.so路徑>'
```

輸出目錄必須全新；環境使用Unicorn2.1.4與pyelftools0.32。這條命令使用原卡來源，換其他持有alias仍須通過成本與輸入檢查，不能據此宣稱338張任意配裝已驗合法。

## 假設與審核邊界

最終敵Card14未觀測欄、BP、response覆寫、RNG、時鐘、mode及Auto均按情境歸因；XML baseHP選作合成response值，不是現在伺服器共享HP。回合上限是80 native turn，實際能否打滿UI40由這套輸入的終局決定。計分SpecialCard／Force／Sex列表未預插成敵卡或套用未知加成。

[根採納](../models/boss-target-native-cohort-acceptance-20261102-v1.json)逐案連到[獨立typed審核](../evidence/boss-target-native-20261102/independent-cohort-review.json)、公開結果與根重算來源。根每場50項純重算、獨審每場314項、生命週期178項與報告／精確事件預算55項分域保存，不相加成效果覆蓋率。審核獨立但非盲審；未觸分支、完整C族、server gross／積分與實服合法性保持未知。各公開包的pending_review是包裝時點，最終接受以根採納和獨審雙對為準。

最初1005有一次依賴路徑漏設失敗，保留started標記與原結果：已hash讀原庫、未構造Uc、0個main／CP終局。補正既有依賴路徑後另開native002，沒有改情境或裝備、沒有自動重試。根純讀檢查器的首版程式筆誤及審者對召喚owner的錯誤假設也保留原版與更正，沒有刪掉失敗。

[舊估分來源欄位更正](../evidence/boss-target-native-20261102/source-locator-erratum.json)：v7的`hypothesis_sources.target_configuration`診斷字串固定指舊兩目標index。這11場實際request與原生來源守門均精確使用v2；數值不由該診斷字串選取。原報告保留，v8已改從實際request標示來源，缺者明示Unknown。

[整批整合接受](../evidence/boss-target-native-20261102/publication-acceptance.json)另列正常CLI 78／0與source epoch獨審536／0。host初輪153項有152通過、1個舊版本斷言失敗；修正後只重跑該項並通過，原失敗保留，沒有宣稱重新全跑。查詢payload竄改反例已在完整內容重建守門被拒。

## 運算量與保存

本機每個main＋coldCP耗時約71.3–120.8秒、中位數78.1秒，已實測最多兩個正常CLI同時執行。這只是這批輸入與主機的量測，不是任意陣容的保證吞吐。後續搜尋先依機制因果與生存條件縮小完整隊候選，再跑D(t)；不全排列持有卡，也不重開已止損韓當／孫權救線。

[完整本機保存索引](../evidence/boss-target-native-20261102/local-preservation.json)記錄所有raw、整份journal、來源預註冊、失敗及審核更正的原bytes與hash；可逆ZIP每個entry已完整解壓回讀，原件保留。Git只收小型原值結果、曲線、來源與接受索引，單evidence≤256KiB，整批≤2MiB。

查詢程式、測試失敗與修正的[第二份本機保存索引](../evidence/boss-target-native-20261102/query-integration-preservation.json)另存，與原生raw大檔分開，原件全保留。
