# 升階238／239：原生codec與evolve來源的有限回歸

> 正式入口為[`sanguo.native_card_evolve.NativeEvolveExchange`](../src/sanguo/native_card_evolve.py)。module與原實跑source逐bytes相同；下文是原codec結果說明，沒有重新執行VM。正式[合成fixture](../models/native-card-evolve-fixtures-0433-v1.json)內保留原人工輸入／預註冊／4組capture的完整UTF8 bytes、8份原writer body與1組CP，全部UID僅人工1／2。內嵌receipt的ignored locator是歷史記錄，正式[pure tests](../tests/test_native_card_evolve.py)不開啟它們，也不需ELF或optional VM套件。
>
> [原獨立peer](../evidence/native-card-evolve-full-review-20261101.json)已通過；原結果spec組裝時的pending字串保持歷史，不回標成之後審核。正式提升另做import／source／fixture／純測試與無ignored依賴檢查，沒有新增原生exchange、battle、Cocos或庫存操作。正式測試時期與實際秒數由[提升收據](../evidence/native-card-evolve-0433-20261101.json)另記，不沿用草稿4＋5測試的時間。

本批以凍結Google Android0.43.3／102原碼，在原包及2026-10-31快取候選兩份精確manifest，各執行兩組明示人工來源。4組主exchange均完成原writer→原parser→原writer逐bytes相等；1組checkpoint重解碼的完整抽出值與公開receipt相等。20個負例全部fail-closed，失敗後20次不restore續用均遭拒絕。這是codec／Card getter的局部接通，沒有玩家升階成功、server合法性或完整登入／Cocos模型的結論。

## 真正接通的資料

原MessageCardEvolve constructor、writer、parser（command238）產生並完整消費32B；原MessageReturnCardEvolve對應函數（command239）產生並完整消費84B。Response原順序是三個i32 header、Card60B、CardEvolvePill8B，最後才是記憶體+14的opaque i32。沒有依記憶體順序自行重排wire。

四組主輸入與結果如下；UID1／2只是人工ordinal，不是帳號識別。兩個profile各執行同樣兩列，所有Card14、request／response header、+3a、Pill及scalar均逐欄等於預註冊人工來源。

| 人工來源 | requestUID→responseUID | 收到evolve | 原getMaxLevel | Card+3a | Pill id/count | opaque scalar+14 |
|---|---:|---:|---:|---:|---:|---:|
| same_uid_returned_evolve5 | 1→1 | 5 | 70 | 17 | 1／8 | 777 |
| different_uid_returned_evolve7 | 1→2 | 7 | 90 | 65535 | 2／6 | -777 |

原getMaxLevel（0x9d341c）直接讀**收到Card**的evolve，結果70／90；沒有取舊卡evolve再加1。兩個原header中保留的負數及raw scalar負值只測資料保真，不被命名為金幣或推成合法消耗。原生JSON Card來源、載入配置會員與finite欄位檢查存在，不等於玩家持有或可養成的驗證。

## UID與60B邊界

原onWebEvolve完整544B沒有檢查requestUID＝response CardUID，亦沒有讀原selected Card。因此新adapter明確保留兩個來源值與人工事件關係，容許不同UID；這不是server認證。實作沒有執行Cocos callback、網路request或Client map更新。

Card物件stride是64B，原Card writer／parser及callback所處理的payload是60B，含u16+3a。尾+3c..+3f不在wire，不能當padding或宣稱由body重建。每次正向response parser的唯讀write observer觀察該尾4B零次寫入，前後相等；既未手填尾值，也不輸出其raw值或個別hash。Source fixture只把明示Card60B／+3a／header／Pill填入獨立source message，沒有寫BattleCard runtime屬性、技能、iterator或Common數值。

## 嚴格失敗與checkpoint

每profile各測10種負例：錯request command、response截斷、trailing、attack NaN、HP Inf、非0result、缺來源、缺Card.evolve、+3a超u16及bool UID。20筆均無可用token、無BattleLogic；失敗後不restore續用被拒。它們是預先登錄的故障輸入，不是把未知native失敗改寫成成功。

唯一checkpoint在原包同UID案例的source writer完成、兩個parser之前擷取。restore後兩個parser／getter與抽出公開receipt全等；不宣稱全VM記憶體、Cocos/UI或庫存狀態完全相等。兩profile共4組主exchange，另1組checkpoint重解碼；不是5場戰鬥。

## 來源時期、時間與依賴

`codec-prereg001.public.json`先於新VM，固定module9f491bf1、runner815e5a4a、人工輸入及5個凍結parent source。原結果summary87b57322保留。執行前4項definition純測試通過（0.008秒）；執行後另5項saved-receipt純測試通過（0.055秒），兩者的時期與目的分開。

本次worker壁鐘86.453秒；原包profile39.797秒、快取候選46.032秒。這些包含runner中的配置／host工作，沒有CPU、載入、codec各別分時，也不推性能倍率。180／420秒是操作間檢查預算，並非OS硬終止；parser每call100萬指令，其餘default200萬，既有8表loader限額不改。

只載入既有8張戰鬥依賴表。完整CommonConfig.Load仍未執行，mutex／locale依賴仍blocked，沒有恆成功stub或手填Common。原NativePlayer source另在constructor前及prereg固定，不假稱凍結parent的executor_sources已自行列出該hash。本批0戰鬥初始化、0終局、0Cocos callback、0庫存更新、0UI／ADB／帳號／Git操作；沒有重跑原成功矩陣，也沒有改凍結core。

## 可用API與仍未知

新獨立`NativeEvolveExchange`接受精確`synthetic_offline_fixture`來源，提供source message建立、原request／response解析及雙token資料檢視。當前不接受真server認證或任意封包的安全宣稱，也不能拿它初始化戰鬥。token綁同session、訊息body hash與明示來源；任何失敗後都須restore才能新嘗試。

server如何核UID、持有、升階值、價格與耗材，完整登入／動態帳號cap，+14語義與Pill所有權、裝備／造型轉移是否合法，以及目前server政策均Unknown。已知MaxEvolveTimes=7與裝備門檻仍沿既有來源，不因這裡evolve5／7可codec就變成玩家動作已合法。正式29個Unknown與Verified狀態沒有改動。

完整人工輸入、source pins、原body、負例及判斷列於[結果spec](../models/native-card-evolve-source-0433-v1.json)、預註冊（正式合成fixture內保留原UTF8 bytes與hash）、[實跑summary](../evidence/native-card-evolve-codec-0433-20261101.json)、[原靜態來源](../evidence/native-card-evolve-source-0433-20261101.json)。舊靜態提案（歷史locator由正式結果spec保留）保持當時「尚未執行」原文，未回填為本次結果。
