# 軍團邪神1101：計分加成來源與結算界線

已由原客戶端來源還原一個可讀的**加成係數helper**，並查清指定結束請求送出哪些欄位。真正的helper呼叫者及伺服器積分公式仍未知，這份規格沒有完成傷害→積分驗收，也沒有新增實戰。

來源適用Google國際Android0.43.3／102，取得與整理日期2026-11-01。[機器規格](../models/guild-boss1101-score-producer-0433-v1.json)保留23個完整函式索引及116個PC anchors；[來源與沿革索引](../evidence/guild-boss1101-score-producer-publication-20261101.json)可把原始locator還原到兩份完整可逆檔案。這是client來源層，沒有升格server／實服Verified。

## 加成係數怎麼累加

`GuildBossEventInfo::CalcPtsParam`的保存反組譯範圍是972B。ABI為X0指向傳入的BattlePlayerInfo、W1是GuildBoss查找ID，回傳S0 float32。查找失敗或傳入牌向量為空時回傳1.0。

它遍歷**呼叫者實際傳入的BPI+0x48 Card向量**，每張64B。每張依序檢查特殊卡ID清單、國別清單、性別selector；每個匹配項目都再加一次 `F32(F32(effectParam)/100.0f)`，每次加法也使用float32。同一張卡可以跨條件多次加成，清單亦未見去重或遇首個命中即退出。

今日1101 XML的effectParam為3，SpecialForce為1／3，沒有SpecialCard或SpecialSex子節點。故這份來源在相應條件下每命中一次增加約0.03；它不是反覆乘1.03。host浮點示例中，一次命中為1.0299999713897705，六次為1.179999828338623；這些只是來源算術示例，並非一場原生結果或六卡推薦。

函式內沒有場上／墓地／HP／存活過濾，也沒有傷害參數或積分整數轉換。**尚未找到真正caller**，因此無法據此斷言server使用初始牌組、包含未上場卡，或在什麼時點計算。既存完整文字dump只排除了直接B／BL及命名PLT caller，未涵蓋間接、外部或server呼叫；找不到caller不表示server不使用它。

## 國別與性別須經原getter

- 國別以 `Card::getCountry` 為準；正數rune對到Prototype503時可用第一參數覆寫模板Country，不能只看卡牌模板。
- 性別以 `Card::isFemale` 為準；rune Prototype504可用第一參數的非零值覆寫性別。504不是國別覆寫規則。
- 缺SpecialSex的−1有完整來源鏈：root保存的常數四字[-1,0,0,-1]，經 `loadGuild` 物件基址與Q0寫入、缺節點跳過寫值、copy ctor與getter複製，再由Calc只比較女性1／男性2。**只對這份1101 XML經原loader形成且未再修改的表，性別分支不加成**；不保證未知caller或server採用這份表。

六個完整NUL字串可綁定effectParam、SpecialCard、SpecialForce、SpecialSex、AbandonCard、AbandonForce。後兩個是限制清單，未被此係數helper拿來加成。已讀80B尾端只有7byte的 `BOSS_SP`，沒有NUL或後綴，完整描述鍵名仍Unknown。[原96B公開收據](../evidence/guild-boss1101-score-literals-20261101.json)保持原bytes及hash；本封裝沒有再讀ELF。

## 結束請求提供了什麼

`MessageGuildBossEnd`的message type是1206。共同Request header為六個i32；其後原create／parse的Guild特定body如下。

| 欄位 | 原來源可確認的內容 | 未確認範圍 |
| --- | --- | --- |
| selector i32 | 從Client欄位拷入，保持opaque | server含義未知，不公開實際帳號值 |
| test byte | ctor為0，mode9來源路徑寫1 | 不延伸推定其他模式 |
| raw_u16 | 指定fresh request空list控制流寫入 `isPlayerDownWin() &1` | wire仍標raw_u16，server解讀未知 |
| BattleRandInfo | 完整byte向量及長度；不序列化內部cursor | 不能推成server確實重跑 |
| 兵法命令list | 原我方player命令清單的i32數量與各元素 | 不推最終積分公式 |

u16的來源不是由2B大小猜測。原fresh ctor先建空list；7cac64跳到7caf78後，7caf8c取downWin、7caf90取低位、7caf94寫sp+2e；request根是sp+8，所以寫到request+0x26，7cafd4再送出。附近不同copy狀態分支保留在完整函式內，未混成這條路徑。

指定原caller／codec沒有識別出獨立的aggregate damage、score或bonusCount欄位。response解析GuildBossEventInfo後會回拷client；這些只能支持client送出可重播材料並接回事件資料，**不能證明server重播、傷害採樣或計分演算法**。舊個人2116與共享HP差144051不拿來倒推公式，共享HP淨差亦不等於gross傷害。

## 原稿、失敗與接受範圍

原來源003的134項、004的274項與各自完整原稿保留。004另綁定root96B literal、缺省性別的load／copy／getter鏈；沒有補server公式。現有封裝中未發現另存的來源作者003／004失敗收據，故不把PASS epoch改標成失敗。

[獨立接受審查](../evidence/guild-boss1101-score-producer-independent-20261101.json)為357／357來源檢核。原review001因reviewer把9條函式內+offset跳躍誤算caller而錯拒；原機讀BLOCKED、未被接受的人讀草稿、counterexamples及更正predicate均完整保留。最初review helper漏允許Markdown來源的失敗也保留。只有review002是接受結論；這不等於原生helper或server驗收。

仍需另行驗證的項目為：原helper實際呼叫、真正BPI集合與時點、server傷害基底、加成套用次序及最終取整。原生helper即使後續通過，也只能驗證該固定輸入的client helper，不會自行解決server缺口。

本頁由root採用為正式來源說明；原候選全文與manifest保持在整合來源檔，提交與GitHub回讀另留收據。本封裝0 ELF／VM／ADB／UI／帳號操作，未修改卡牌或銘文。
