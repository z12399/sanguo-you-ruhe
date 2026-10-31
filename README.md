# 三國又如何：AI 攻略與戰鬥分析

以可追溯資料、可驗證規則和可重播計算，逐步回答組隊、牌序、技能交互作用、模式目標與資源投入問題。

私人儲存庫：[z12399/sanguo-you-ruhe](https://github.com/z12399/sanguo-you-ruhe)，主分支 `main`。更新日期：2026-10-31（Asia/Taipei）。雲端工作目錄用於運算；完成後須提交 GitHub 才算保存。ChatGPT 專案附件不會自動與倉庫雙向同步。

## 目前能做什麼

**已建立可執行戰鬥模型及牌序搜尋，正在校準。** 目前以28區魔*曹植為首個範圍：15個卡牌模板、65個技能列，能實際計算召喚、複製、吞噬、復活、光環及傷害；已跑完六張持有卡的720種牌序。入口見[可執行模型](docs/executable-model.md)，尚未完成全卡表、各模式及實戰校準。

- 以 JSON 分類保存卡牌、技能、狀態、兵法、銘文、符文、將緣、模式與培養；每個重要欄位獨立記錄來源、版本與可信度。
- 檢查 ID、引用、未知值、證據與衝突，再重建 SQLite 供查詢。
- 執行具種子、實例身分、因果紀錄及快照的戰鬥狀態機；以原生程式與圖鑑交叉核對結算及生成數值。
- 以 `model-run` 運算候選、`model-search` 比較選卡／牌序、`model-compare` 找實戰可見差異；未知效果與不完整運算不參加排名。
- `simulate` 保留已驗證適配器門檻；可執行候選使用 `model-*`。目前排名不等同遊戲最佳組合或勝率。

目前正式資料收錄 **129 個來源、226 項欄位斷言（196 Reported、30 Unknown）、29 項 Unknown 規則、6 項戰鬥觀測**。其中2份普通劇情與1份魔王正式挑戰錄到起迄結算，另3份魔王試打為部分錄影；不把6項都當作完整戰報。已有4個歷史新將描述候選、沮授2025年面板與0.43.3包內完整技能記錄，以及探地牢資料；這4名不是已確認的最新四張，完整最新十張順序仍未知。新增快照見 [0.43.3資料與限制](docs/client-snapshot-0433.md)；早期模組測試見 [原批次結果](docs/module-trial.md)。

## 本機採集與客戶端快照

依使用者指引，已確認 **首頁 → 菜單 → 卡牌圖鑑** 可調星數與等級。諸葛亮5★70、夏侯霸4★120、虎豹騎3★200、青州兵3★120的四組面板均與原生成長公式一致，包含生成卡；[圖鑑查核](evidence/catalog-model-check-20261031.json)保存來源。接下來卡牌資料優先由圖鑑取得，戰鬥用於驗證交互作用。

已保存同套件 `org.longs.cardgame.longs` 的兩份安裝包基底快照，各有九份原始 XML、來源與雜湊清單：

| 快照 | Card 配置 | Skill 記錄 | 範圍 |
| --- | --- | --- | --- |
| [官網直裝0.42.0（96）](evidence/client-resources/official-0.42.0/manifest.json) | 466 | 4,135 | 舊包未找到沮授，啟動要求更新；保留供歷史比較 |
| [TapTap 0.43.3（102）](evidence/client-resources/taptap-0.43.3/manifest.json) | 472 | 4,261 | 已讀取沮授Card ID 182及完整矢北5文字 |

Card 配置包含重名、敵方、召喚及占位，不能當作可用武將數；Skill 記錄含等級／變體，不能當作獨立技能數。兩份快照都不等同現行伺服器規則，新增ID也不代表推出順序。

本機已在獨立Android 11環境啟動 `org.longs.cardgame.longs`，完成畫面標示4.53M的熱更新，登入頁顯示 `Version 0.43.3.18`。目前凍結的是APK `0.43.3` 基底資源，未提取或比對該熱更新內容。姓名／身分號欄位是本次中國渠道／混服流程的觀測；該流程未完成註冊或進服，沒有該渠道實戰觀測。

研究目標已依使用者更正為國際服。現已正常安裝並啟動 `org.longs.cardgame.google` 0.43.3／102，完成4.53M熱更新至畫面版本0.43.3.18；本輪註冊表只有4–20字元帳號、密碼與確認密碼，未出現姓名／身分號欄位。明確重填研究帳號憑證登入後，已使用內建隨機命名建立新角色，進入董卓新手序章。這補充了原先UserProvided的免實名資訊在本輪流程的本機觀測，無需使用者完成中國渠道實名。

安裝來源是APKFab鏡像，Google包與longs參照包的證書不同，官方Google公鑰身分仍未核對；九份XML與既有TapTap快照原bytes相同。註冊期間曾短暫顯示來源／關聯未知的22級角色，該畫面已隔離，沒有歸屬給新研究帳號，也未在該畫面戰鬥或消耗資源。已通過一次停止程式、重新啟動及再次進入同一新手畫面的檢查；後續2026-10-31已完成教學、取得免費沮授圖鑑預覽及兩份普通劇情戰報，重啟後回到同一Lv5角色；地牢入口顯示50級開放，尚未進入。現行進度見[本輪採集](docs/international-session-20261031.md)。詳見[國際客戶端來源與實機進度](docs/international-client-20261030.md)及[國際服實機收據](evidence/international-runtime-20261030.json)。

Windows PowerShell 在倉庫根目錄執行：

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.client_catalog --resources evidence/client-resources/taptap-0.43.3 summary
python -m sanguo.client_catalog --resources evidence/client-resources/taptap-0.43.3 card 182
python -m sanguo.client_catalog --resources evidence/client-resources/taptap-0.43.3 skill 4140
python -m sanguo.client_catalog --resources evidence/client-resources/official-0.42.0 summary
python -m sanguo.capture --help
.\scripts\research-emulator.ps1 status
```

查詢會核對凍結 manifest 與每份 XML 的大小及 SHA-256；來源被改動或指定版本矛盾即阻擋。詳見[客戶端資料查詢](docs/client-catalog.md)、[ADB 採集](docs/local-capture.md)及[長戰鬥錄影](docs/local-capture-scrcpy.md)。完整 APK、模擬器映像與原始錄影保留本機；兩批各九份文字資源、來源與工具納入 Git。

本輪環境、96項測試、實機採集檢查及渠道歷史見[執行紀錄](docs/local-run-20261030.md)。[首輪驗收收據](evidence/local-pipeline-acceptance-20261030.json)保留longs混服當時的觀測；後續國際服角色建立與新手進入另見[國際服實機收據](evidence/international-runtime-20261030.json)。

## 魔王資料與可執行模型

[候選模型](docs/executable-model.md)已完成720牌序、每序3個種子、原模型及反序壓力測試，共4320次完整運算。[執行收據](evidence/executable-model-run-20261031.json)保留結果及實戰差異。原順序64種子均未匹配正式D全部可見約束，目前不提供遊戲最佳牌序結論；反序分支亦不代表另一套同等可能的原生排序。

已保存[魔王採集總覽](docs/boss.md)、[0.43.3包內配置](docs/boss-packaged-0433.md)及[八個主卡ID的36筆技能原文](docs/boss-skills-0433.md)。四份新增原始XML涵蓋六類魔王的12個配置變體、兩類軍團邪神、特效與禁用卡、試打價格及獎表；它們是包內候選，尚未證明涵蓋現行全部新舊魔王。

116區研究角色以16場免費劇情戰鬥升至Lv10後，取得40回合限制、每輪10次／100傷害得1分說明及兩種獎表，但開戰受未填值的等級提示阻擋；這段歷史保留於[原採集收據](evidence/boss-collection-20261031.json)。後續已依使用者授權登入28區Lv76既有角色，取得當輪敵方三張卡及雷暴、六張持有卡及淨化、虎豹騎／典韋／青州兵／張郃及我方夏侯霸的戰鬥中完整面板，並保存一場完整正式挑戰與三份部分試打。正式結算顯示5689×1.65、累計9388；本輪4次試打與1次正式挑戰共花25元寶，剩8075，正式次數剩9，未分解卡牌或改動既有銘文。資料分層與缺口見[魔王案例模型](docs/boss-model.md)，原始識別畫面只留本機。

## 立即執行

Python 3.12 以上，執行與測試僅用標準函式庫；在倉庫根目錄執行，不需安裝第三方依賴。

Windows直接執行候選模型：

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo model-run --scenario models/caozhi-owned-v1.json --seed 0 --output outputs/model-seed0.json
python -m sanguo model-search --scenario models/caozhi-owned-v1.json --objective boss_damage --seeds 0 1 2 --budget 2160 --candidate-strategy enumerate --output outputs/model-orders.json
```

兩個輸出路徑須尚未存在；`boss_damage`是模型對魔王本體實際扣除生命，尚未對應遊戲積分。實戰對照及模型限制見[使用入口](docs/executable-model.md)。軟體180項測試通過，與遊戲校準分開判定。資料與既有工具：

```bash
PYTHONPATH=src python -m sanguo validate
PYTHONPATH=src python -m sanguo readiness
PYTHONPATH=src python -m sanguo build-db --output outputs/game.sqlite
PYTHONPATH=src python -m sanguo synthetic-demo --seed 7
PYTHONPATH=src python -m sanguo skill-probe --claim claim:jushou-panel:liangmou-base-expression --var self_attack=2060
PYTHONPATH=src python -m unittest discover -s tests -v
```

`skill-probe` 按明確指定的來源公式做局部算術，示例輸出1736.00；保留來源與等級5前提，不宣稱實際傷害、連鎖或現行規則已驗證。`build-db` 產物可重建，不提交二進位資料庫。`synthetic-demo` 完全由人工測試條件構成；正式 `simulate` 預期回傳 `blocked` 與 exit code 2。CLI 的 `--data` 相對目前工作目錄；在其他目錄執行時必須指定資料路徑。

## 體系如何組成

| 層次 | 主要文件或路徑 | 回答的問題 |
| --- | --- | --- |
| 資料與證據 | [資料模型](docs/data-model.md)、`data/`、`schemas/`、`templates/` | 知道什麼、哪個版本、憑什麼知道？ |
| 遊戲調查 | [來源索引](docs/sources.md)、[初查](docs/public-research.md)、[規則缺口](docs/rules.md) | 已找到哪些資料，還缺哪些證據？ |
| 數值與事件 | [可執行模型](docs/executable-model.md)、[核心接口](docs/engine.md)、`battle_model.py`、`roster_model.py` | 每張卡如何結算，召喚、複製、復活如何互動？ |
| 策略分析 | [模型搜尋](docs/executable-model.md)、`model_analysis.py`、[分析框架](docs/analysis-framework.md) | 如何運算牌組、牌序、假設敏感性與實戰差異？ |
| 校準與研究 | [實驗計畫](docs/experiments.md)、[階段目標](docs/roadmap.md) | 下一個最有價值的未知機制如何確認？ |
| 新將與地牢試驗 | [結果](docs/module-trial.md)、[沮授](docs/jushou-skills.md)、[地牢](docs/dungeon.md)、[局部驗算](docs/probes.md) | 哪些技能可算，哪些資料仍缺？ |
| 正確性 | `tests/` | 軟體是否運作正確？與實戰驗證分開管理。 |

## 下一步

沿圖鑑補卡牌、各星技能及造型，將缺少的Prototype翻成可執行效果；先綁定目前實卡的完整技能向量、兵法時機與UI回合映射，對照戰報最早可見差異，再校準計分及擴充組合搜尋。地牢還缺連續層狀態，其他魔王與銘文／符文組合尚未接入。來源未知的22級角色畫面持續排除；最新十位名單也不能按客戶端ID排序補齊。具體順序見[模型進度](docs/executable-model.md)與[roadmap](docs/roadmap.md)。

本機已建立獨立 Android 11 研究環境，使用既有 SDK Emulator、WHPX 與軟體繪圖，不更動舊雷電實例。未購買服務、未啟用排程或付費主機，尚未配置 GitHub Actions。圖鑑核對後研究模擬器已停止；卡牌未分解，既有銘文未改動。

接續工作先讀最新 `main`、[AGENTS.md](AGENTS.md)、[規則](docs/rules.md)、[來源](docs/sources.md)，再依 [roadmap](docs/roadmap.md) 推進。
