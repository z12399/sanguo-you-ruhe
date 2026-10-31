# 地牢實服來源：卡包、保存編隊與前戰bridge

前批截止於 2026-10-31 的 `drafted001` 公開cache與`045`空布陣：二十張初選候選、選卡中七張已選及初選後八張卡包。接續零槽批另到`deckv2001`七卡保存編隊及真來源離線前戰bridge；兩批收據、source與截止點分開保留。本頁不合併本次地牢戰鬥、scene診斷或posthoc，沒有已成立的manual holdout、終局／跨層校準或完整模式通過結論。

前批匿名有限模型為[rog-initial-draft-observed-20261031.json](../models/rog-initial-draft-observed-20261031.json)，原整合來源見[full-model-rog-live-wire-20261031.json](../evidence/full-model-rog-live-wire-20261031.json)；新零槽批見[full-model-rog-zero-slot-20261031.json](../evidence/full-model-rog-zero-slot-20261031.json)。正式資料仍為129來源、226斷言、29項Unknown規則與6項戰鬥觀測；新來源沒有自動新增正式戰報或升格規則。

## 已取得的來源鏈

| 階段 | 實際資料 | 可以支持的結論 |
| --- | --- | --- |
| `initial001/002` | 兩次雙讀穩定的client cache；raw progress0、空pool、六個空保存Deck；Common十二個選定原值相同 | 當時快照一致；空值也可能來自constructor/default，不能證明已收到成功server response |
| `choice001` | 仍是空pool，兩個不明int向量的count均0 | 候選選卡不是直接從這兩個RogInfo向量讀出 |
| `rog-card-choice-initial001` | 有根popup，二十個候選CardID、七個已選、required count8；6023次／78824B唯讀，已驗helper且連線關閉 | 候選來自獨立GetCard response→popup來源鏈；是模板ID，沒有UID／持有宣稱 |
| `drafted001` | 130次／35190B唯讀，pool八張完整Card14；prebattle selection gate由先前0變成1；六個保存Deck仍空 | 完成初選後的公開cache投影；沒有直接觀測response hook，不將gate／非空pool當成功response旗標 |
| `045`及獨立圖像審核 | 空布陣0張、畫面八槽、統率0/124；八張詳情的等級／星級／AT／HP逐項對pool吻合 | 這些有限UI約束可核對；沒有完整runtime battle state或伺服器合法性結論 |

每次cache都以 [LiveRogStateSnapshot](live-rog-snapshot.md) 核GOT／guard、原函式指紋與兩遍資料一致。未知scalar、兩個日期、Card+0x3a／尾四bytes、Deck私有欄只保留公開的缺口描述與必要count，沒有公開其值、個別hash、名字或原UID。雙讀穩定窗仍可能有ABA或callback內撕裂；它不是原子觀測。

[初選popup decoder](live-rog-card-choice.md) 沿 Director→currentScene→children 找唯一RogLayer，再取其+0x228、驗popup型別與scene membership；候選與已選vector分別有直接native producer／consumer。不能把二十個候選填成RogInfo的pool，或把兩個不明向量按數字外觀改叫卡牌／銘文。

## 八張卡包不是已布陣八張

候選原序為 `49,4,41,106,52,206,7,13,119,18,102,16,32,112,250,50,104,28,204,9`。popup直接保存的已選向量只有前七張；後續pool的有序八張對應候選前八張。這不是最後一個「八張已選popup」的再次採集，也不跨來源合併實例身分。

| pool slot | 配置綁定卡名／ID | 等級／星 | 來源AT／HP | 詳情印出統率 |
| ---: | --- | --- | --- | ---: |
| 0 | 賈詡／49 | 50／5 | 405／3100 | 20 |
| 1 | 張郃／4 | 50／5 | 1133／4400 | 17 |
| 2 | 張繡／41 | 50／5 | 926／5355 | 19 |
| 3 | 黃月英／106 | 50／4 | 395／3550 | 13 |
| 4 | 嚴顏／52 | 50／5 | 770／5260 | 21 |
| 5 | 張苞／206 | 50／3 | 518／3150 | 10 |
| 6 | 王異／7 | 50／5 | 705／4650 | 19 |
| 7 | 趙雲／13 | 50／5 | 820／5420 | 17 |

卡名透過有hash的配置與pool CardID綁定，截圖未直接印數字ID。八筆保留各自slot alias，即使UID均為特殊零值也不合併。完整十四欄見匿名模型；圖像審核只確認上表投影，沒有讀出完整Card object或技能結果。

前七張印出統率合計119、八張合計136；此空布陣畫面的上限是124。卡包內容、可見槽位及已保存編隊是三個不同來源，本批不能據此宣稱八張能同隊。選取前八張是採集操作順序，不是配隊推薦；本批沒有已布陣牌序或地牢戰果。

## Common原值與條件原生context

十二個選定Common值保持raw來源：RogLevel50、RogPlayerLevel50、RogNewCardLevel5、RogRefreshMoney0、RogMaxReset10、RogMaxRefresh10、RogPlayerLevelUp5、RogGetInscription1、RogEventMoney1、RogMoneyLevel50、RogRestartMoney1、RogMaxRestart3。同為50的入口等級、模式起始等級與付費進度閘是不同欄，不能合併成一條規則；raw費用0／1也不表示已實際扣費或永遠免費。

[NativeRogContext](native-rog-context.md) 已完成一個可運算切口：將有來源的raw progress0、Common起始level50及間隔5投影到隔離VM，再真正載入指定manifest的ExpConfig並執行原三getter。原包與快取候選各90列、每列五值回查通過；兩份已保存初始cache在兩配置下均得到level50、牆HP18800、統率124。此124與稍後空布陣顯示相同，但沒有實機RoleExp全量等價或地牢戰鬥HP回查。

context持續標示 `DerivedVerified=False`、`server_response_received_verified=False`、`live_ExpConfig_equivalence_verified=False`。這是**有源條件運算**，不回填早期RogInfo adapter的null輸出，也不假稱完整CommonConfig.Load已成功。原pthread_mutex_lock失敗保留；getter若讀取未投影Common欄會明確失敗，未用普通帳號統率／HP或假mutex補值。RoleExp的slot欄亦沒有自動變成部署槽上限。

## UI文字、程式規則與完整模式

活動說明八段已由另一代理重讀，數字／條件未發現實質轉錄差異。文字包括初始隨機20選8、部分關卡增卡／選銘文、刷新及重置機會、排名獎勵嚴格高於50層。本批實際驗到的是當次20候選與初選卡包；沒有實驗所有刷新、重置、失敗、銘文或100關後分支。原文字在50／100邊界的重疊及100關後抽卡頻率未明處均保留，不能拿說明文字補成server轉移模型。

目前四層分開：原生RogInfo能接六種response並置換狀態；LiveRog／popup能讀有界來源；NativeRogContext能作條件運算；本批實服投影只到卡包／空布陣。尚缺完整初始化producer、非公開必要欄、實際編隊合法性、地牢戰鬥與跨層server資料，所以 `complete_mode=False`、`server_response_received_verified=False`。沒有將新模型作為可直接啟動的完整RogInfo fixture。

前批截止點之後另發現v1支援域缺口：UI保存七卡加一空槽成功後，v1 decoder以固定碼`deck_identifier_outside_proven_domain`拒絕，沒有回傳state，原失敗保留。前批空Deck模型仍有效，不能將v1說成已能讀全部合法編隊；空槽0的原生補證、獨立v2及七卡來源由以下接續批另外記錄，不回標前批收據。

## 接續零槽批：保存編隊與前戰bridge

056原圖可見「陣容保存成功」、無兵法及119/124。原`deck001`的v1採集60次／34786B後在decks階段回傳error，沒有部分state，helper已驗及連線關閉；失敗碼和原檔均保留。原生`RogDeckNode`以0補足或清除卡位，保存時保留中間／末尾0，只有全0才縮成空vector。獨立[LiveRog v2](live-rog-snapshot-v2.md)承認這個有源0域，仍不承認任意負數或large64 sentinel。v1已正式保存，不修改其source／收據或把新欄回標舊結果。

根代理重採`deckv2001`：152次／48638B唯讀、helper已驗且關閉。pool仍為原八張，current Deck0的完整raw slots為`[49,4,41,106,52,206,7,0]`、strategy0／turn0。raw八槽與原生getter壓縮後七張Card分開保存；這次只是前七張按畫面順序存入，非最佳牌序或配隊推薦，也不使八張總136能部署於124。

[NativeRogStateV2](native-rog-state-v2.md)只為零槽新跑兩配置四格，共八次原RogGet往返與八對query checkpoint，沒有重跑或重標v1六種response套件。另以這份真實已保存cache作[匿名衍生fixture bridge](../evidence/rog-deckv2-real-bridge-20261031.json)：完整必要私有原值→原writer／parser→assignment／resolve，保留raw8並解析七卡、無兵法；accept/query重播一致。Message成功wrapper與Deck匿名名字由caller明示提供，沒有攔截或認證真serverbody，`server_response_received_verified=False`。

成本直接對已assignment狀態的原getter七卡vector呼叫`ConfigManager.calcCost`，得到119，逐卡原getter合計相同，與056的119/124吻合。此無裝備案例的成本運算未讀Common body／guard，沒有手填成本表，也沒有因此通過完整Common Load、全部成本分支或實機RoleExp等價。Card十四欄及匿名UID後的0..3b來源byte私下回查相等；3a數值、兩日期／opaque／未知scalar／Deck私有欄及body／其hash不公開。尾四bytes不回填，wire60不冒稱live64全等。

原NativeRogContext仍嚴格綁v1 decoder／layout來源，不自動接v2；其50／18800／124維持有源條件子域。這批止於前戰保存狀態與離線bridge，完整初始化、對局保留驗證及跨層server轉移仍待各自證據；後續戰鬥、scene error與posthoc另立批次，不能併入本次驗收。

## 另一條線：稍後Replay只做wire codec

[裸 Replay wire adapter](native-wire-replay.md) 能保存Card14+3a、兩BP+60、Dialog、八個時間short及commands；原生wire不存RNGposition，fresh初始化也會reset0。此adapter的兩場ordinary人工對局與CP重播仍綁run003的舊source；之後v2只提前純converter匿名域檢查，四項pure tests通過，舊source／tests／doc／收據bytes都有明確保留定位。

根代理對第二場魔王的**稍後**完整八short來源，另產生990B derived anonymous body。獨立離線審核重新pure轉換、獨立解完990B且所有欄位一致：六張玩家來源卡、三張敵卡、八時間值及256B tape。這個真來源的Card3a／BP60／Dialog／source RNGposition皆0，非零域仍依另一份人工證據；沒有初始化或run，沒有捕獲真server packet，也沒有丟掉boss tuple改跑普通終局。原先預測、終局對照與早期缺失時間欄均未改寫。

各來源、獨立審核、實作測試及原始失敗分層保存；這一批文件整合沒有跑VM、實讀process或操作帳號。後續布陣、對局與跨層若取得新證據，應另立批次，不接到本批截止點冒稱已驗收。

## 後續獨立批次：第一場事後校準

[第一場地牢戰鬥](live-rog-stage001-posthoc.md)已另立實際Replay／原生運算／影像對照：UI13敗北、城牆0／7584及六個場位的AT／HP吻合。原定手動保留流程未成立，場面讀取拒絕且max80保持條件值，因此仍是posthoc；本頁較早批次的截止點、null與來源hash不回標。結算後cache的相等觀測亦沒有使跨層server規則完成。


## 第二場地牢條件預測（2026-10-31）

新增[第二場地牢條件預測](live-rog-stage002-conditional.md)：預測先推送後，實際UI12勝利、城牆16843／2130、四場位AT／HP與四次兵法序列吻合。遊戲自然停在首個兵法點後才按Auto，字面不中斷政策未成立；max80未成功實讀、完整G仍未通過。成功後觀察到進度0→1及下一關銘文popup，尚未選取銘文。完整[來源、失敗與獨立審核](../evidence/live-rog-stage002-calibration-20261031.json)另批保存，不回寫前戰或第一場posthoc的截止點。


## 地牢銘文候選有源模型（2026-10-31）

新增[地牢銘文候選模型](live-rog-inscription-choice.md)：唯讀取得五個Inscription ID並由原生consumer接回名稱與技能配置；首份torn保留、第二份穩定。第一項修葺4顯示1040，尚未確認或賦予，未操作主帳既有銘文；1618／1620／1621的候選與模式池路徑仍與server產生器及實際效果驗收分開。[來源與整合](../evidence/full-model-rog-inscription-choice-integration-20261031.json)保留失敗、靜態／純測試與實讀各自截止點。
