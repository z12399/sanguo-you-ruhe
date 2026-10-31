# 第1地牢：事後有限畫面校準

這場的第13回合、雙牆0／7584、六個場位的AT／HP及「失敗」畫面，與後來的原生離線結果吻合。**這是事後有限約束校準，並非forecast或保留測試成功。** 原manual門檻沒有成立，初始live battle scene採集也失敗；沒有因結果吻合而改寫這些沿革。

機器收據見 [live-rog-stage001-posthoc-calibration-20261031.json](../evidence/live-rog-stage001-posthoc-calibration-20261031.json)，控制偏差見 [原政策偏差收據](../evidence/live-rog-stage001-policy-deviation-20261031.json)。本批只有第1場地牢，沒有第2戰、配隊推薦或完整模式驗收；正式29項Unknown及既有data觀測計數不變。

## 初始來源與控制限制

完整初始Replay已取得：七張玩家卡、八張敵卡、256B原生亂數帶。原來想在開始後切manual並固定預測，但未裝己方兵法時UI只見x2與跳過，沒有預期的Auto／manual控制；沒有執行manual暫停。另一份live battle採集在scene graph返回`invalid_pointer`，沒有state，不能與Replay合稱成功的初始完整VM快照。原預註冊、採集失敗及等待逾時都保留。

這次運算使用凍結`NativeReplayBattle`與原純converter，沒有改卡值、牌序或tape：`route=rog_start`、`boss_initialization=None`；玩家兵法ID0、command list空，敵方來源仍為ID1／Lv60／gate4。JSON只投影六個時間鍵，原八個raw short全0來源另留；沒有填入日期或多出的時間欄。原生parser內部完整Card vector回查通過，不等於重建live Card尾四bytes。

模型上限80只由指定原成功consumer新建BattleLogic、原constructor預設80的**靜態條件**支持。live max欄沒有成功讀到，第13回合的畫面也不能證明上限恰為80。這項條件保持未知／條件性，不因終點吻合升格。

本機運算記錄為13:59:27至14:00:10 UTC，政策偏差收據寫入時間為14:03:27 UTC。收據寫入時刻不是實場結束時刻；分類依manual門檻未成立及既有觀測沿革，沒有把較晚文件當成事前預測證明。原預註冊未修改，亦沒有已固定並發布的本場forecast。

## 原生結果與重播

原生執行582個microstep、583個暴露快照，終局為internal turn26／phase4、UI第13回合、玩家敗北；玩家牆0／max18800、敵方牆7584／max13100。這些max、phase及其餘完整模型欄位是離線結果，沒有全數從影片讀到。

從start checkpoint再跑一次，兩份完整trace gzip逐byte相同，四組觀測也相同；runner另明確assert兩份`LiveBattleSnapshot.snapshot_logic`終局view相同。獨立native審核直接核了保存的兩份trace與四觀測，第二份終局view沒有另存獨立檔，其相等依據仍是runner的assert。這是暴露輸出重播，不是完整VM byte相等，也不是第二個獨立VM實驗。

## 與三張原尺寸幀比較

獨立視讀只從`end-215.png`與`end-216.png`讀六張卡；兩幀均顯示第13回合、下方牆0、上方牆7584。下表位置以每側由左至右0起算，對照模型的獨立`Card.position`欄，沒有用compact deque index代替。

| 側／位置 | 畫面卡名 | 模型CardID | 畫面與模型AT／HP |
| --- | --- | ---: | --- |
| 下／0 | 王平 | 79 | 685／330 |
| 上／0 | 鮑三娘 | 108 | 1130／3241 |
| 上／1 | 周倉 | 135 | 746／3085 |
| 上／2 | 劉備 | 9 | 1034／6315 |
| 上／3 | 黃月英 | 106 | 3528／5200 |
| 上／4 | 張苞 | 206 | 854／5100 |

數字CardID是模型／來源欄位，圖片沒有印出ID；鮑三娘、劉備、黃月英亦有同名配置變體，沒有靠名字或畫風唯一推定ID。可見名字、位置與數字的對照，不證明完整實例身分、召喚／變形來源或技能因果。

`frame-220.png`字面為「失敗」，符合玩家敗北；modal遮擋卡面，沒有從此幀再讀六張卡的數值。兩張未遮擋幀與後續modal是有限畫面來源，不合稱同時取得完整native終局。圖層也沒有被解碼成status、冷卻或剩餘次數。

實際live的完整牌庫／手牌／墓地、maxHP／base值、RNGposition、status／技能向量、pending queues、精確native phase與max-turn欄仍未觀測。這次只通過列出的可見約束，不是逐事件、全terminal、server轉移或完整地牢模式驗收。

## 原媒體、審核與保存

原video的ffprobe及完整decode返回0，時長599.807811秒、無audio stream；media-check仍保留1297行nonmonotonic DTS與7行repeat summary，共1304行。不能寫成無警告乾淨解碼。215／216／220只是抽幀請求定位，不當精確遊戲時鐘或事件間隔；本批沒有重新decode或重製像素。

native input／receipt／CP與三原幀視讀由不同代理獨立審核，兩份回執及原幀／原video／程式hash都在機器收據定位。原媒體含帳號抬頭，只留本機引用與hash，沒有轉錄身份、原UID／live地址或將像素加入Git。新doc／收據沒有更改既有程式、來源、預測、政策或general docs。

這個吻合支持指定版本、指定初始來源下的有限終點投影；manual控制失敗與live scene解碼失敗仍是後續工作。下一個保留測試須另定可實行控制流程及驗收規格，不將本次事後結果回填成前瞻成功。
