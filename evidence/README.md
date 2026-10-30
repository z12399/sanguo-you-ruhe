# 證據快照

本索引記錄沮授公開原圖與兩批客戶端XML的來源及適用範圍。完整APK、模擬器映像與原始錄影保留本機；本頁所列Git證據包括小型原圖、文字資源及雜湊清單。

## 公開技能面板

| 檔案 | 原始出處 | 取得與辨認 |
| --- | --- | --- |
| `screenshots/jushou-20251011.jpg` | [仁：雷電法王銘文測試，2025-10-11](https://www.taptap.cn/moment/725991265501450123) 第1張附圖 | 2026-10-30取得；原圖未改動 |

原圖URL、SHA-256及裁切限制見 `source:jushou-panel-20251011`（`data/sources/jushou-panel-20261030.json`）。圖中等級、裝備及數值只屬該張面板實例；不代表裸卡基礎值或當前所有版本。可讀技能文字的數值轉錄為 Reported；未以此宣稱戰鬥結算已實測。

## 客戶端原始XML快照

| 目錄與凍結清單 | 取得入口 | APK身分 | 配置記錄 |
| --- | --- | --- | --- |
| [client-resources/official-0.42.0/manifest.json](client-resources/official-0.42.0/manifest.json) | [官網直裝APK](https://cdn.longsgame.com/download/sgyrh_420.apk) | `org.longs.cardgame.longs`，0.42.0／96 | 466 Card、4,135 Skill；舊包未找到沮授 |
| [client-resources/taptap-0.43.3/manifest.json](client-resources/taptap-0.43.3/manifest.json) | [TapTap正式商品頁](https://www.taptap.cn/app/15537) | 同套件，0.43.3／102 | 472 Card、4,261 Skill；含沮授Card 182及完整矢北5文字 |

每批均保留九份原XML：CardBaseInfo、CardSkill、Inscription、Rune、Strategy、RogInfo，以及help、TextStrings、TextStringsT。manifest記錄完整APK SHA-256／大小／來源URL、取得時間與逐檔bytes／SHA-256／ZIP CRC；狀態均為 `packaged_not_live`。查詢工具會先比對九份原檔與manifest，任何內容或版本矛盾即阻擋查詢與匯出。

Card筆數含重名、敵方、召喚及占位；Skill筆數含等級／變體。兩者都不能當作可用武將數或獨立技能數。0.43.3完整技能文字另立 [claims](../data/claims/client-0433-20261030.json)，沒有修改2025年原圖或回填其裁切Unknown。來源ID、hash與適用版本詳見 [來源索引](../docs/sources.md)及[新版快照說明](../docs/client-snapshot-0433.md)。

本機新版完成畫面標示4.53M的熱更新後，登入頁顯示 `Version 0.43.3.18`；目前這兩份包內快照沒有提取或核對該熱更新內容。註冊尚未完成，沒有登入後的地牢或戰鬥證據。套件基底、熱更新、伺服器配置與實戰驗證分開記錄。
