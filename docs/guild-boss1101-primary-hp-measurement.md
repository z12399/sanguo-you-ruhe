# 今日邪神1101：逐筆原王生命扣除量

本頁適用於國際Google0.43.3／102、凍結AArch64原庫31ee與明示Guild1101條件輸入。現在可用獨立記錄器累計原王每筆實際扣血，與原有傷害小計、共享HP淨差及伺服器積分分開。

## 這次量到了什麼

沿用[生存／輸出方案](guild-boss1101-mainline-comparison.md)的六張持有卡，成本123；完整Card14、裝備、兵法、敵卡、tuple、牌序、Auto控制與亂數帶均不變。原生main及完整coldCP各2010次exec、UI40終局，原王最終HP130889916。v4首輪整體耗188.06秒，包含初始化與兩個終局；不是單場純核心效能。

**186筆來源合格的生命扣除量合計385004。** 每筆都須對回原`receiveDamage`的entry／return、同一原王pointer、原4B HP位址、實際store PC、LR／SP及寫後值。此例原王全程維持正生命，沒有納入回血、免死修正、重入或未知writer。主王的定義沿用初始選定實例，不能把四名敵護衛或我方複製物合併計算。

初始500000000到共享T131274920的覆寫是模式初始化。記錄器保留七筆setup寫入及其來源，沒有把這段差額算作傷害。其後依每筆API實扣相加；起迄淨差只用於檢查連續性與漏寫，不能反過來填入答案。

獨立審核直接從raw核對3290項、186筆扣血與41個曲線點。新main與既存舊main的完整gzip及解壓bytes相同，main／CP及副錄main／CP也各自相同。因此這次增加觀測沒有改變該場既有戰鬥。原107與執行110個來源pin的差異另逐檔核清：只多active binding、有效情境與原情境三項；原錯誤的直接list全等假設及失敗事實均保留。

| 來源版本 | 本批新增終局 | 原語義 | 逐筆量測 | 整體實耗 |
| --- | --- | --- | --- | ---: |
| v4首次完整副錄 | main＋coldCP | 與既存v3整份gzip相同 | 186筆／385004 | 188.06秒 |
| v4b終局身分檢查 | main＋coldCP | 與v3及v4整份gzip相同 | 186筆／385004 | 181.08秒 |

這是**同一個陣容情境、兩個來源版本**，不算兩套陣容。v4b新增66項獨立增量核對，原193筆writes、746列API、186筆terms及整份measurement bytes均與v4相同。新副錄只插入一筆通過的終局guard及相應序號增量；全部差異可逆還原。108與執行111個pin也只多上述三種確切檔案。原王allocation400B、owner、CardID586、source lineage與generation均吻合；沒有issue、pending或生命週期衝突。

來源審核、完整可還原raw及去識別配對見[保存索引](../evidence/guild-boss1101-full-primary-HP-preservation-20261101.json)，有限接受定義見[機讀接受模型](../models/guild-boss1101-primary-hp-acceptance-20261101-v1.json)。原3290項與新增66項分列，不把重用證據再算作新發現。

## 記錄器的範圍

既有observer本來就會捕捉active且已watch、尚未freed的guest HP重疊寫入，startExtra也已在該窗內。本次補的是更早的原constructor身分、HPBase／HPMax、正常host寫入通知、每筆寫入完成證據，以及setup與第一個效果的界線。沿用原guest memory hook分送資料，不安裝第二個相同memory hook；host通知仍只執行一次原寫入並保持原bytes。

來源資格包含`store.LR == base.returnPC`及`store.SP == base.entrySP - 0x50`。舊純host候選漏驗這兩項的反例已保留，正式ledger改為拒絕。未知寫入、漏記、未完成寫入、HPMax變更、回血、修正或生命週期不合時，量測回Unknown，不以淨差替代。

上述認證限制針對原王本體。我方回血、增生命上限及其他卡牌效果仍由原生引擎執行；遇到王本體超出已驗範圍，保留完整戰鬥與具體缺口，再擴充量測。

原v4在終局已會把allocation缺失列為issue、阻擋有限認證。v4b再加強解參照前的大小／存活、原source與generation、owner及CardID檢查；不是把原v4或run001改稱失效。兩個binding及各自輸入／raw／來源版本分別保存，後繼版本不能回寫早期證據。

## 正常離線入口

```powershell
$env:PYTHONPATH = 'src;outputs/native-oracle-deps'
python -m sanguo.guild_boss check --experimental-primary-hp-v1 --scenario models/guild-boss1101-mainline-survival-output-scenario-v1.json --lineup card47 card260 card192 card194 card190 card214
python -m sanguo.guild_boss run --experimental-primary-hp-v1 --scenario models/guild-boss1101-mainline-survival-output-scenario-v1.json --lineup card47 card260 card192 card194 card190 card214 --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild-runs/primary-hp-new001
```

新flag只收明示conditional／Auto情境，必須main加完整coldCP；不沿用舊recorded手動例外。正常check不讀ELF或建立VM，run使用版本化原始來源。CLI與保存報表附量測檔ref、status及指定範圍的數值；原metrics的gross與server欄位保持原樣。

**385004是這個固定輸入及原王實例的available-HP damage。** 它尚未證明server使用哪種傷害計分，也沒有認證其他陣容、所有RNG或其他魔王。原王有限假說估分3752–4427仍是未校準投影；不能當實服分數界限或套舊2116擬合倍率。焦點輸入0／14、完整技能族10／125與A–H0／8保持；這批沒有登入、Computer Use、新實戰、卡牌／銘文修改或真金購買。
