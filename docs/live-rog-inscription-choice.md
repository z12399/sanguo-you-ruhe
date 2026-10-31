# 地牢銘文：實際賦予與主帳前後比對

更新：2026-11-01（Asia/Taipei）。Google國際版APK0.43.3／102、UI0.43.3.18。下方折疊區完整保留2026-10-31候選採集時「尚未賦予」的原文；那是操作前的歷史截點。後續在11月1日00:18已選候選2063「修葺4」，賦予地牢模式CardID49；這次操作沒有改動主帳既有銘文。

[事前固定計畫](../evidence/live-rog-grant-plan-20261101.json)在操作前指定2063／49，依「首個候選及無銘文模式卡」固定取樣，沒有宣稱配隊優選。[模式操作前](../evidence/live-rog-mode-pregrant-20261101.json)與[操作後](../evidence/live-rog-mode-postgrant-20261101.json)兩份穩定唯讀快照比較同一模式CardID集合，唯一已解析卡欄位變化是49的`inscription: 0→2063`。這是接收後client快取觀察，沒有攔截server回覆封包，也不以賦予成功代替這場實際技能效果驗收。

[主帳前後比對](../evidence/live-rog-main-inventory-grant-comparison-20261101.json)在本機用私有真UID逐一配對：327張卡的UID集合及完整64B均相同，包含既有銘文／符文、未命名`+3a`與尾4B；110筆銘文庫存記錄的ID與數量全相同。110包含109個正ID及一筆獨立標記的raw ID0記錄，並非110種已證可裝備銘文。沒有公開真UID、個別私有hash、位址或帳號身分。

這個不變量只適用於賦予前後兩個穩定觀察窗及已讀client欄位；同PID／library base不證process啟動時刻或登入session，也**未證server長期隔離、所有帳產或完整持有／裝備合法性**。原失敗baseline及torn候選採集全部保留，沒有拿失敗輸入作比較。模式獎勵流程與主帳writer的靜態區分見[原生轉移規格](native-rog-inscription-transition.md)。

後續為讀取真正幻境寶庫，另外完成已授權的30次普通元寶抽取。[那次之後的庫存比對](../evidence/live-phantom-main-inventory-comparison-20261101.json)是327→338張、新增11張且0移除；原327張完整64B仍相同，原109個正ID銘文數量全相同，新增2個正ID，raw ID0記錄33302→33332。這些獎勵使「整份庫存完全不變」為false，不能與地牢賦予時的110筆0變動混成同一時點。當期來源與花費見[幻境採集](saturday-phantom-vault.md)。

整合證據見[實際獎勵與庫存範圍](../evidence/full-model-rog-reward-actual-20261101.json)。本次更正只重讀既有來源及新唯讀捕捉，未再賦予、改主帳銘文、分解卡牌、抽取／刷新寶庫或真金付款；不新增C族接受或完整模式通過。

<details>
<summary>2026-10-31候選採集時原文（完整保留，尚未進行後續賦予）</summary>

# 地牢銘文候選：實讀、型別與配置接點

日期：2026-10-31。Google國際28區、APK0.43.3／102、UI0.43.3.18的當次地牢進度1。此批接在[第二場地牢校準](live-rog-stage002-conditional.md)之後，保持原戰鬥預測與原靜態／純callback證據不變。[實讀收據](../evidence/live-rog-inscription-choice-20261031.json)保存兩次採集、完整原生型別鏈與獨立審核。

目前已取得五個真正候選InscriptionConfig ID，並接回名稱／技能配置。**尚未確認選取、選目標卡、賦予或放棄獎勵，也沒有驗收它們在這場的實際效果。** 第一個詳情只顯示「修葺4，[主動]恢復己方城牆1040點生命」，不把文字或參數當真caller戰鬥證據。

## 有源的候選模型

| 原順序 | Inscription ID／已證技能鍵 | 顯示名 | Prototype | 原參數序列 |
| --- | ---: | --- | ---: | --- |
| 0 | 2063 | 修葺4 | 55 | 1040 |
| 1 | 2239 | 假死4 | 338 | 2000 |
| 2 | 2093 | 勇氣4 | 252 | 150 |
| 3 | 1995 | 紅粽 | 94 | 102、715、4、60、11、0 |
| 4 | 2078 | 刃甲4 | 205 | 100、70、1、2 |

JSON保留配置原拼寫「勇气4／红粽」及全部原節點、條件、召喚欄與有序children；文字敘述用繁體顯示名。Inscription表的五個rare原值皆4，section原值仍是未在此批命名的數字。參數保留配置型別與順序，沒有自行替每個數字命名效果、機率或單位。

這不是看見同值ID後直接連表：原`loadInscriptionConfig 0xa35254`以XML inscription.id查Skill map，將SkillConfig的首字串複製到InscriptionConfig+10；`UIInscriptionName.init 0x7326a4`讀該名稱。`Detail.initDetail 0x840e6c`以同ID查getSkillConfig並讀+30的描述。另一條真正執行輸入鏈是`Card.getSkills 0x9d3a2c`把正的Card+24加入技能ID清單，`initSkills`逐項交`createSkill`。完整13函數、67個anchors與6個relocations見[型別來源收據](../evidence/live-rog-inscription-choice-typed-source-20261031.json)。這證明client的鍵關係，不證明尚未選取的Rog獎勵最後會改哪一個Card欄位或server如何生成回覆。

## 失敗與成功採集分開

第一次capture001於consistency_check回傳torn／memory_changed_during_capture，無state；2625次／34978B，helper已驗並關閉。該次沒有region差異私有紀錄，不能猜成特定動畫、ticker或程式缺陷。

不改decoder或pointer／scene規則，另以全新capture002、retries0採集：4079次／54739B，11個函數碼及GOT／guard核對、全部觀察region重讀均通，callback另記0個重讀差異，helper已驗並關閉。候選依原序保存，selected為空、required原值1。沒有把失敗重標成功、沒有回傳部分候選，也沒有改寫RogInfo的opaque vectors。

[正式reader](../src/sanguo/live_rog_inscription_choice.py)及[11項純callback測試](../tests/test_live_rog_inscription_choice.py)來自已審草稿；正式promotion只有layout路徑及測試import適配，原layout／static JSON逐byte保留。純測試、實讀一致性與遊戲效果是三個不同範圍。

owner+230持有的popup必須附著於已驗scene，不能據此保證它是topmost。實讀後的原尺寸截圖另外確認當時五選一視窗可見；隨後只點開第一個詳情，還未按其確定／取消。詳情覆蓋原popup也說明附著與可見不同。記憶體reader不讀名字、真UID或主帳庫；含識別header的原圖只留本機，Git僅存來源索引與hash。

## 獎勵轉移仍需實場輸入

[原生流程](native-rog-inscription-transition.md)已區分1618取候選、1620送模式CardID及Inscription ID、1621回傳完整Card池的路徑。目標UI查RogInfo模式池並在局部副本把CardID作選擇鍵，Rog成功callback更新模式池；普通主帳writer則更新owned Card tree並扣銘文數，不能混用。

既有`NativeRogState`六種完整RogInfo response與本次候選／賦予的不同message分開，沒有將本次視為那些response已執行或server產生器已閉合。下一個模型輸入應為明示的新獎勵操作前後完整模式Card池與主帳不變量；實際回覆未取得前，不預填Card.inscription、bless或其它欄位。

本批未賦予或改動既有銘文、未分解卡牌、未花元寶、未開始第2關戰鬥。client靜態未見主帳writer不保證server隔離。五個候選不是目前主帳持有量，也不是配隊推薦；正式129來源／226斷言／29Unknown／6觀測不變，完整模型仍未完成。

</details>
