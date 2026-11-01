# 首個逐關來源驗收：桃園結義

日期：2026-11-01；Google國際0.43.3原ELF、runtime_cache_20261031。Story2／簡單／route0的來源與入場投影已獨立接受，**黑箱逐關1／972；boss／mode0／20、群推廣0、接受群0／25，完整B及A–H仍未通過**。可查[版本化接受底帳](../models/encounter-blackbox-acceptance-20261101-v1.json)；原契約的初始零計數是歷史來源，沒有回寫。

原f3da規則、310645完整兩版期待先在2b2da0c發布；額外卡原UI前置循環及exact manifest在32d6403發布並全文回讀，32.300276秒之後根代理才正常單次Start。這是既有UI／升級曝光已揭露的producer保留案例，不能當歷來未見完整對局。Story1改算法後只作事後校準，原固定一步失敗保持；不挪用它補第二個通過的群保留樣本。

## 模型預測與外生來源

模型預測空primaryNPC、enemyBP level2／icon256／城牆1700／兵法gate7、四兵法欄0、Dialog20002與空Victory；七個有序Extra分別是敵256／257 Lv60星2、281／283 Lv60星1，友9／11／12 Lv60星5，銘文／符文／skin均依原來源預測。原生出生及入場光環依完整原配置執行。實收敵卡／BP／兵法／Special不餵回模型；獨立反事實改動這些實收欄位也不會改組裝輸入。

玩家持有的當次輸入、匿名UID關係及0、實際RNG帶與初始位置、時間、opaque欄與兵法命令仍明示為外生來源。這是給定這些來源的條件性戰鬥模型，不預測server的亂數、身分或日曆算法。原literal期待的phase0仍為null，沒有事後填值；預先發布的初始化算法產生光環後有效狀態，之後才與實機比較。

## 實際驗收

[獨立source／result審核](../evidence/story2-source-acceptance-20261101/independent-source-result-review.json)核65個public refs及完整發布鏈。12項raw比較全部一致；空主牌組使項數少於Story1的25項，不是省略卡欄。單Start及enemy材料變更排除「context已換、Replay仍舊」的陷阱，Replay／context與三來源fence均穩定，稍後overlay的完整base.state精確等初始Battle。

[原生結果](../evidence/story2-source-acceptance-20261101/native-prospective-result.json)的main與整份configCP各執行5次原execTurn，在原isExtraCardStarted第一次true立即停，共各6個view；完整已解state、13張卡、61有序技能槽／null及rawcountry均與實機一致。965B衍生body、兩整run objects及完整readbacks也全等，輸入未改。沒有搜尋phase、額外多走步數、改tape或數值。原result的provisional false／0保留，正式接受由新底帳明示，不改原件。

這只驗收宣告的初始投影，不涵蓋完整VM、技能內部全部成員、isSameCountry行為或Dialog UI，也沒有全事件／全戰鬥G驗收。群內仍缺第二個有效的未調整保留案例及全分支審核，不能由本關推成整群552個Story成功。

## 實際消費與結束觀測

此關只正常Start一次，次數10→9；報價3AP，畫面體力108→107是跨恢復與cache刷新的淨值，實際AP扣量仍Unknown。沒有按Auto，之後正常對話結束並顯示勝利／條件達成；XP209681→209963是觀測，不推導獎勵公式。另存terminal各view，但聯合fence未建立，不把它們當同一原子終局或G驗收。未掃蕩、購買、分解卡牌或更動既有銘文。

原完整journal、ELF、checkpoint及識別媒體仍在本機；公開[來源archive](../evidence/native-story2-source-acceptance-archive-20261101.json)保exact aliases及來源時期，不宣稱新clone附帶私人檔或完整VM環境。
