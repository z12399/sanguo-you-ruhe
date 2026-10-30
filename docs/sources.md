# 資料來源索引

取得日期：2026-10-30（Asia/Taipei）。來源按批次保存在 `data/sources/`，支持的欄位斷言在 `data/claims/`；下表為初始公開調查來源，後續快照批次列於文末。

初始調查9個來源、10項 Reported 資訊；加入新將、地牢及兩批本機客戶端資源後，總計25個來源、57項欄位斷言（53 Reported、4 Unknown），另有29項 Unknown 規則與0項實戰觀測。來源被收錄不代表文中每一項資訊已驗證；官方商店、包內描述與實戰結算證據分開處理。

| 來源 ID | 連結 | 類型 |
| --- | --- | --- |
| `source:official-home-20261030` | [上海珑思网络官方主站](https://www.longsgame.com/) | official_website |
| `source:google-play-20261030` | [Google Play：三國又如何－最燒腦卡牌策略遊戲](https://play.google.com/store/apps/details?hl=zh_TW&id=org.longs.cardgame.google) | official_store |
| `source:apple-tw-20261030` | [台灣 App Store：三國又如何－十二年經典硬核搭配卡牌](https://apps.apple.com/tw/app/id1189069195) | official_store |
| `source:taptap-android-20261030` | [TapTap 官方 Android 商店頁及遊戲資訊](https://www.taptap.cn/app/15537/all-info) | official_store |
| `source:taptap-server-20261031` | [longsgame：2026年10月31日新服預告](https://www.taptap.cn/moment/864962175582601497) | official_announcement |
| `source:taptap-moderators-20261030` | [TapTap 三國又如何官方論壇人員資訊](https://www.taptap.cn/group/28178/info) | platform_metadata |
| `source:taptap-guide-event-20251003` | [longsgame：2025國慶攻略徵集公告](https://www.taptap.cn/moment/723180795597949761?group_id=28178) | official_announcement |
| `source:taptap-inscriptions-20190819` | [銘文攻略（一）普通銘文：官方帳號轉載玩家文章](https://www.taptap.cn/moment/15214065047570063) | official_repost_player_guide |
| `source:official-guide-undated` | [官方域名上的開局、卡組與技能文章（待複核）](https://www.longsgame.com/guide-start.html) | official_domain_undated_guide |

商店版本只是渠道展示資訊，不代表玩家的伺服端規則配置。主站與 Google Play 的搜尋／開啟結果有日期及頁面快取差異；舊銘文攻略屬玩家文章轉載，另有無日期文章含異常文字，均已在來源 notes 中記錄。沒有把它們的未核實數值導入正式規則。

新增來源須附網址或可持續取得的檔案位置、取得日期、發布日期（未知留 null）、適用範圍及限制。原始遊戲錄影或圖片另存，索引記錄來源位置與可選 SHA-256；不把大型媒體無限制提交 Git。引用轉述應保持精簡，避免整篇文章轉存。

詳見 [公開資料初查](public-research.md) 與 [資料模型](data-model.md)。

## 本輪新增證據批次

| 資料檔 | 內容 |
| --- | --- |
| `data/sources/general-release-candidates-20261030.json` | 沮授官方公告與新卡描述的歷史版主攻略 |
| `data/sources/jushou-panel-20261030.json` | 沮授技能面板原圖、SHA-256與截斷限制；小圖已保存於evidence |
| `data/sources/dungeon-20261030.json` | 官方版本史、卡池報告、闖關回顧及排行榜／獎勵截圖索引 |
| `data/sources/client-resources-20261030.json` | 官網直裝0.42.0 APK與包內Rog說明，2個來源 |
| `data/sources/client-0433-20261030.json` | TapTap 0.43.3 APK、CardBaseInfo、CardSkill及Rog說明，4個來源 |

兩批APK均為 `org.longs.cardgame.longs`，與Google Play渠道套件不同。每批九份 XML 保留原始 bytes、ZIP CRC與SHA-256，查詢前會比對凍結manifest：

| 包內快照 | 取得入口 | 凍結清單 | 配置記錄 |
| --- | --- | --- | --- |
| 0.42.0（96） | [官網直裝APK](https://cdn.longsgame.com/download/sgyrh_420.apk) | [official-0.42.0/manifest.json](../evidence/client-resources/official-0.42.0/manifest.json) | 466 Card、4,135 Skill；舊包未找到沮授 |
| 0.43.3（102） | [TapTap正式商品頁](https://www.taptap.cn/app/15537) | [taptap-0.43.3/manifest.json](../evidence/client-resources/taptap-0.43.3/manifest.json) | 472 Card、4,261 Skill；含沮授Card 182完整技能記錄 |

Skill筆數含等級／變體，Card筆數也不是可用武將數。完整APK來源的 `content_hash` 指APK本身，XML來源的hash指對應原檔；manifest另外保存逐檔雜湊，不能混用。新版4個來源依序為 `source:client-0433-apk-20261030`、`source:client-0433-cards-20261030`、`source:client-0433-skills-20261030`、`source:client-0433-help-20261030`。詳見[0.43.3快照](client-snapshot-0433.md)與[查詢限制](client-catalog.md)。

實際啟動另完成畫面標示4.53M的熱更新，登入畫面顯示 `Version 0.43.3.18`；未提取、雜湊或比對該熱更新資源，因此正式包內來源的 release 保持 `0.43.3`。註冊仍未完成，沒有把登入／註冊畫面當作遊戲機制或實戰觀測。上述快照均標示 `packaged_not_live`，不能取代現行面板或伺服器規則。

新來源的版本與可信度限制分別見 [新將候選](new-generals.md)、[沮授技能](jushou-skills.md) 與 [探地牢](dungeon.md)。公開來源存在不等於最新十張名單完整，歷史模式條文也不自動視為現行設定。
