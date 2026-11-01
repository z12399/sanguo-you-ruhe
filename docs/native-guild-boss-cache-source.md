# GuildBoss當頁快取與guild限制：一次唯讀來源

2026-11-01，Google國際服Android0.43.3／102、凍結ARM64 ELF31ee9c…a1e4a。這次只解開軍團邪神頁面快取與guild表的ID／limit投影，**沒有接受新的boss來源案例**。B逐關仍3／972、boss／mode0／20、群0／25，原server軸、C9／125、完整A–H0／8及G均不增加。

[原公開快照](../evidence/live-guild-boss-cache-and-guild-limits-20261101.json)的採集窗為03:10:52.640205–03:11:01.739761 UTC，約9.099556秒。root由已可見的「軍團邪神」開啟同頁後，僅執行一次O_RDONLY讀取，沒有新Start、試打、挑戰、刷新或支出。公開授權摘要記「軍團邪神／張遼」、活動尚未開始、倒數1:00:23、剩10、限制40及灰色按鈕；這是root原私人畫面的文字摘要，本候選作者未重新視讀原圖，也不用名字推CardID或把倒數當成已驗遊戲時鐘。

|這次實讀的有界投影|值|
|---|---|
|唯一有根GuildBossLayer的cached BossShowInfo|ID1101／limitTurn40|
|guild manager第二個vector有序ID|1100、1101|
|上述兩列limitTurn|逐列40|
|scene／傳輸|719節點；3820次、55698B；helper已關閉|

原始Guild constructor最後寫入的primary vptr、typed GOT／RELA、真正enterEvent目的物件，以及getGuildBossShowInfo第二個vector均有完整原碼來源。reader只讀layer+0x270的8B、guild24B header、兩列各8B及guard第一byte bit0。它沒有沿DailyBoss猜偏移或接受DailyBoss／暫時TitledLayer vptr；沒有讀名字、UID、未命名body、normal表、時鐘或guard高七位元組。

9個完整函式在前後核SHA，所有觀察資料region二讀相等，retries=0。這是穩定視窗，不能擴大成原子快照、ABA排除、帳號session或topmost／visibility認證。兩固定配置的guild投影均為1100／1101各40，數值吻合仍不代表整份載入XML或有效搜尋路徑相同。

[白名單sourcearchive](../evidence/native-guild-boss-cache-sourcearchive-20261101.json)保留完整來源、layout、程式、原manifest／prereg與公開測試記錄。作者16項純測試約1.109秒，獨立readiness另16項約1.093秒，兩個時期均只有人工callback；原「尚未實讀／pending」記錄不回填成成功。之後才有root實讀及[獨立saved審核](../evidence/native-guild-boss-cache-saved-review-20261101.json)，後者沒有重capture或VM。本次候選整理沒有重跑任何測試、decoder或原生程式，archive也不冒稱移位後可直接執行的CLI。

**UI Guild選擇來源與戰鬥callback分開。** UI enterEvent先取GuildBossConfigManager，沿共用now／next邏輯後取getGuildBossShowInfo；既有Guild戰鬥callback另沿normal BossConfigManager／getBossShowInfo。cached1101可能是now或next fallback，快取寫入時間未知；不能據此聲稱active1101、callback或server仍會選1101。這批沒有讀liveLogic，也不推導80、兵法gate、模式、真正request／response或最終敵方Card／BP／RNG。

後續依[正式黑箱契約](../models/encounter-blackbox-contract-20261101-v1.json)：先固定有源selector／request及期待，再取得真正battle-consumed投影，將身份、時間與tape等外生來源分清；不能由UI名稱、cache、兩列限制或人工XML填入server敵方資料。未見欄位保持Unknown，這份快取不構成新戰鬥或完整來源驗收。
