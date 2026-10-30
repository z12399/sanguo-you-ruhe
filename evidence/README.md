# 證據快照

本索引記錄沮授公開原圖、兩批客戶端XML及國際客戶端靜態／實機收據的來源與適用範圍。完整APK、模擬器映像與原始錄影保留本機；本頁所列Git證據包括小型原圖、文字資源及雜湊清單。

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

歷史 `org.longs.cardgame.longs` 中國渠道／混服流程完成4.53M熱更新後，登入頁顯示 `Version 0.43.3.18`；該流程的實名彈窗與未完成進服保留為當時觀測。兩份包內快照均未提取或核對熱更新內容。

## 國際客戶端來源與實機收據

[國際客戶端靜態收據](international-client-0433-20261030.json)記錄APKFab鏡像XAPK、五個APK雜湊與簽章，以及九份XML和既有TapTap快照完全相等的結果。Google包與longs參照包使用不同證書，官方Google公鑰未核對；實機可執行不會補足此來源認證。九份XML不重複凍結，原快照的來源身分與hash維持不變。

[國際服實機收據](international-runtime-20261030.json)另記本輪正常安裝的 `org.longs.cardgame.google` 0.43.3／102、4.53M更新後畫面0.43.3.18，以及明確輸入研究憑證後建立新角色、進入董卓新手序章的過程。本輪註冊表未出現姓名／身分號欄位。來源／關聯未知的22級角色畫面隔離不作分析，沒有在該畫面戰鬥或消耗資源；普通實戰、地牢及完整登入持續性尚未驗證。

含帳號的原始截圖／影片只留本機 `outputs/`，帳密以DPAPI保存在倉庫外，不提交Git。套件基底、熱更新、渠道、伺服器配置與實戰驗證分開記錄，詳見[國際客戶端說明](../docs/international-client-20261030.md)。
