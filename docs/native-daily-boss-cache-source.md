# DailyBoss頁面快取與normal限制：一次唯讀來源

2026-11-01，Google國際服Android0.43.3/102來源、凍結ELF31ee9c…a1e4a。這次只解開頁面快取及normal表兩個欄位，**不接受新的boss來源案例**。B逐關仍3／972、boss／mode0／20、群0／25，server軸與完整B／G不變。

[原公開快照](../evidence/live-daily-boss-cache-and-normal-limits-20261101.json)的採集窗為02:58:21.015659–02:58:30.735413 UTC，約9.719754秒。root經正常活動導航與橫向滑頁到「魔王入侵」，沒有試打、挑戰或消耗。原私人畫面只由root看；公開授權摘要記「活動尚未開始」、倒數23:02:02、剩10、限制40及灰色按鈕。本頁作者／審核沒有重新視讀私人圖，也不把倒數換算成已驗遊戲時鐘。

|這次實讀的有界投影|值|
|---|---|
|唯一有根DailyBossLayer的cached BossShowInfo|ID1000／limitTurn40|
|normal manager有序ID|1000、1010、1001、1011、1002、1012、1003、1013、1004、1014、1005、1015|
|上述12列limitTurn|逐列40|
|scene／傳輸|754節點；4016次、58066B；helper已關閉|

九份原函數code前後驗hash，三個typed GOT及全部觀察region二讀相等，retries=0。這是窗口穩定而非原子／ABA／帳號session認證。只讀8B的cached ID／limit、normal24B header與各列8B，沒有讀名字、UID、未命名BossInfo、guild表、時鐘或guard高七位元組。完整原layout／讀取程式及source-build失敗、原14pure時期保留在[白名單sourcearchive](../evidence/native-daily-boss-cache-sourcearchive-20261101.json)；[獨立saved審核](../evidence/native-daily-boss-cache-saved-review-20261101.json)只核公開結果及來源，沒有重capture／VM。

cached ID可能是now或getNext fallback，讀到1000不證事件已開、active Boss1000或callback仍會選它。實際callback-time selector、server boss、完整request／response、兵法gate與mode仍Unknown；只有ID／limit相同也不能斷言整份XML版本／搜尋路徑。

**80是條件式來源推導，不是本次live BattleLogic讀值。** 成功的原boss callback若正常取得normal列且limit>=1，才設limit<<1；所觀察支援域的12個limit都是40，故該分支結果80。原Logic constructor預設80另有來源，但這次未建立Logic、未執行getNowBoss／clock／遊戲getter，也沒有消除strategy gate、raw response或其他模式的需求。

後續採集依[正式黑箱契約](../models/encounter-blackbox-contract-20261101-v1.json)：先固定有源request／selector與規則，再取真正battle-consumed Card／BP／兵法／RNG等投影，分清外生identity／時間／tape。不能以這份cache或人工XML值填server敵方資料，不要求與戰鬥無關的整份RoleBase作虛構前置。舊內部工作計畫未整份匯出，本說明只重述正式契約及明列原始code來源。
