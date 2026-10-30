# 0.1.0 驗證紀錄

日期：2026-10-30（Asia/Taipei）。環境：雲端工作環境，Python 3.12.14；未使用使用者本機。沒有啟用 GitHub Actions 或付費運算服務。

## 已執行

| 檢查 | 結果 |
| --- | --- |
| `PYTHONPATH=src python -m unittest discover -s tests -v` | 45 項通過 |
| `PYTHONPATH=src python -m sanguo validate` | 9 sources、1 game entity、18 rules、10 claims、0 observations；無格式／引用錯誤 |
| `PYTHONPATH=src python -m sanguo build-db --output outputs/game.sqlite` | 重建成功，各類筆數一致 |
| `PYTHONPATH=src python -m sanguo synthetic-demo --seed 7` | 人工事件鏈完成，保留種子、因果紀錄與統計；battle_outcome=null |
| `simulate` CLI 整合測試 | 正確回傳 blocked、exit code 2；不產生真實勝率 |
| `python -m compileall -q src tests` | 通過 |

測試包括：未知值拒絕計算、取整與疊加次序、外部 Decimal 設定不改變結果、重複事件排序拒絕、因果順序及種子重播、事件上限保留未完成狀態、證據與版本範圍檢查、長觀測鏈、循環依賴、失敗資料不覆寫既有 SQLite、統計分母與數值溢出處理。

另經獨立程式審查，修正了外部十進位環境影響結果、Verified 規則缺少同範圍實戰證據、長觀測鏈遞迴溢位及資料型別檢查缺口。

## 驗證邊界

這些結果證明基礎程式與資料完整性檢查可以工作，**不代表遊戲公式、卡牌技能或對戰預測已驗證**。現階段18項核心規則全部 Unknown，沒有實戰觀測。真正的遊戲適配器、回放比較器、陣容搜尋器尚未實作；其接口與研究方法在分析框架及實驗文件中定義。

目前 SQLite 是可重建的 JSON 查詢快取，並非包含完整武將資料的成品資料庫。所有數值算例都使用人工資料，不將人工計算結果提升為遊戲規則。
