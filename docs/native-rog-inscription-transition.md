# 探地牢銘文候選與目標流程

日期：2026-10-31。範圍為Google國際客戶端0.43.3／102的凍結arm64 ELF，SHA `31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a`。這批包含靜態型別鏈、純read-callback工具及人工記憶體測試，沒有ADB、實機讀取、VM或UI操作；沒有選取、放棄、確認或施加銘文。它與第二場戰鬥校準分開，不改寫舊收據。

完整函數、relocations及指令anchors見[靜態證據](../evidence/native-rog-inscription-transition-0433-20261031.json)；實讀工具使用[凍結layout](../evidence/native-live-rog-inscription-choice-layout-0433-20261031.json)。兩份JSON與已獨立審核的ignored draft逐byte相同，因此仍保留原`kind`、draft來源與本機索引，沒有把靜態審核改標成實服觀測。原始草稿及獨立peer留在`outputs/rog-inscription-transition-20261031/`及`outputs/rog-inscription-transition-peer-20261031/`。

## 候選回覆與選擇

`RogLayer.onBattleClick`在既有gate與`getRogItemType`分支成立時發`MessageRogGetInscription`，command **1618**。成功response的`+0x18`為`vector<int32>`，原parser按count讀4B元素。`onWebRogGetInscription`將候選複製給`RogInsPopupLayer.create(1, ids)`，將popup存到`RogLayer+0x230`；此處沒有將RogInfo的opaque vectors改名或回寫。

popup候選在`+0x168`、已選vector在`+0x180`、要求數量在`+0x198`。refresh把候選包成GeneralRewardInfo type15的InscriptionRewardInfo，詳情介面`initId`使用同一識別，故型別是InscriptionConfig ID。它不是憑數值相同而被當作SkillID。詳情result4才加入已選vector；達到要求數量後，callback回傳選中vector，此時尚未對Card套用銘文。

`RogLayer.onSelectInscriptionReturn`取第一個ID存`RogLayer+0x238`，再開目標選卡。`RogBlessCardSelectLayer.setInscription`只寫**選卡layer自身**的`+0x240`，不是`Card.inscription+0x24`。空選擇另走放棄提示；確認後可發0／0的RogBless。純reader不呼叫這些分支，也沒有將關閉popup當成無副作用操作。

## 目標卡與保存回覆

`RogBlessCardSelectLayer`的refresh虛表slot實際指向`RogDeckCardSelectLayer::refreshCard 0x7404a8`，不是`CardSelectLayer::refreshCard 0x7f4148`。前者查`Client+0xfb8`的RogInfo模式池；後者才查主帳owned UID map。

Rog的`getRogCardInfo`依模式池`Card+8`的CardID找值，複製已知欄到局部Card。物件stride64與已知field payload60分開，未宣稱尾4B等價。UI refresh再把**局部副本**UID欄替換成CardID作選擇鍵，所以onCardClicked讀首欄低32位有模式CardID語義；不是從原持有UID截斷猜CardID，也沒有改模式池原Card UID。

目標確認回傳模式CardID。`onRogBlessCallBack`以它及暫存InscriptionConfig ID構造`MessageRogBless`，command **1620**：`+0x20`為target模式CardID int32，`+0x24`為InscriptionConfig ID int32，原writer各寫4B。request沒有owned Card UID64；實際server如何產生回傳Card內容仍未知。

`MessageReturnRogBless`回傳`vector<Card>`。已初始化Client的成功`onWebRogBless`將vector assign到`Client+0x1000`，即RogInfo`+0x48`模式池，另設`Client+0xfe4=1`並清UI選中ID。

普通主帳的`InscriptionBlessLayer.onWebBless`則明確寫`Client+0x13c0`的owned Card tree，並在`Client+0x1458`的InscriptionInfo map節點將count減1。本次Rog callback未見這兩個主帳writer；這個結論依完整函數、型別與目標鍵，而非相同ID。**這不保證server或其他非同步push不改主帳資產**，也沒有授權修改既有銘文。尚未取得選擇後的真response，不能聲稱已驗模式Card最終銘文、費用或server隔離。

## callback唯讀工具

`LiveRogInscriptionChoiceSnapshot(callback, base).snapshot(retries=0)`位於[程式](../src/sanguo/live_rog_inscription_choice.py)，只使用傳入的read callback，不帶ADB、process API、VM或UI能力。實機來源必須由呼叫方另外取得；本批沒有採集真候選ID。

工具核原函數碼、Client／guard／popup-vtable GOT，由已證Director→scene作有界BFS。它要求唯一RogLayer及唯一inscription popup，owner的`+0x230`必須指向scene中的正確class，才讀兩個int vector及原required count。這證明owner持有的popup附著於scene，**不證明它是topmost、目前可見或未被後續目標選卡層覆蓋**。

輸出保留候選與已選的positive signed32配置ID及原序、重複項；這條Rog callback要求原required值1，缺值不補0。沒有讀名字、真UID、主帳庫或RogInfo opaque vectors。每個觀察region重讀，code與GOT再核；torn、錯class、越界不回partial state。雙讀不等於原子快照或排除ABA。

`completed`只代表穩定的client popup view；空候選也可能是穩定view，不能證收到server資料。輸出明列`server_response_received_verified=False`及`server_or_main_account_isolation_verified=False`，不形成推薦或獎勵操作指示。型別、code、root、scene、vector、budget、torn及隱私門檻由[11項純callback測試](../tests/test_live_rog_inscription_choice.py)覆蓋，不是原生效果或實機驗收。

實際候選ID與文字仍待另外授權的唯讀採集；不沿用曾撤除的字形猜讀。後續若取得ID，必須以有版本配置對回Inscription條目，不把SkillID、主帳持有與模式獎勵混為一項。
