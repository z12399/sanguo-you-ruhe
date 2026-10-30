# 三國又如何：AI 攻略與戰鬥分析

以可追溯資料、可驗證規則和可重播計算，逐步回答組隊、牌序、技能交互作用、模式目標與資源投入問題。

私人儲存庫：[z12399/sanguo-you-ruhe](https://github.com/z12399/sanguo-you-ruhe)，主分支 `main`。更新日期：2026-10-30（Asia/Taipei）。雲端工作目錄用於運算；完成後須提交 GitHub 才算保存。ChatGPT 專案附件不會自動與倉庫雙向同步。

## 目前能做什麼

**0.1.1 已加入沮授面板資料、技能局部驗算與探地牢研究；尚非已校準的遊戲模擬器。**

- 以 JSON 分類保存卡牌、技能、狀態、兵法、銘文、符文、將緣、模式與培養；每個重要欄位獨立記錄來源、版本與可信度。
- 檢查 ID、引用、未知值、證據與衝突，再重建 SQLite 供查詢。
- 執行安全數值運算、明確取整與加成順序；執行具種子、因果紀錄及統計的通用事件核心。
- 提供基礎卡、技能、狀態、持有實例、實戰觀測範本，以及陣容／順序／投資的分析與實驗規格。
- 真實對戰尚無經驗證規則組及適配器。`simulate` 會拒絕執行；人工算例不能當作遊戲勝率。

目前收錄 **19 個來源、47 項欄位斷言（43 Reported、4 Unknown）、29 項 Unknown 規則**。含4個新將描述候選、沮授3項技能的面板資料及探地牢模式；這4名不是已確認的最新四張，完整最新十張順序仍未知。尚無實戰觀測。詳見 [本輪測試結果](docs/module-trial.md)。

## 立即執行

Python 3.12 以上，執行與測試僅用標準函式庫；在倉庫根目錄執行，不需安裝第三方依賴。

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
| 數值與事件 | [核心接口](docs/engine.md)、`src/sanguo/formulas.py`、`engine.py` | 數值怎麼算，事件如何排序與追蹤？ |
| 策略分析 | [分析框架](docs/analysis-framework.md)、`src/sanguo/analysis.py` | 如何比較牌組、牌序、加成與資源投入？ |
| 校準與研究 | [實驗計畫](docs/experiments.md)、[階段目標](docs/roadmap.md) | 下一個最有價值的未知機制如何確認？ |
| 新將與地牢試驗 | [結果](docs/module-trial.md)、[沮授](docs/jushou-skills.md)、[地牢](docs/dungeon.md)、[局部驗算](docs/probes.md) | 哪些技能可算，哪些資料仍缺？ |
| 正確性 | `tests/` | 軟體是否運作正確？與實戰驗證分開管理。 |

## 下一步

先確認使用者所指十位的名單與實際平台、伺服器、客戶端版本。優先補沮授技能欄下半部、地牢「比賽規則」頁與連續兩層的戰前／戰後狀態。確認出場 → 攻擊 → 死亡 → 勝負的最小規則組，再接入真實對戰適配器。新增卡牌與研究機制可並行；完整卡表不必先於首個經驗證模型完成。

不購買服務、不使用本機 GPU、不啟用排程或付費主機。目前未配置 GitHub Actions；這輪測試在雲端工作環境執行。

接續工作先讀最新 `main`、[AGENTS.md](AGENTS.md)、[規則](docs/rules.md)、[來源](docs/sources.md)，再依 [roadmap](docs/roadmap.md) 推進。
