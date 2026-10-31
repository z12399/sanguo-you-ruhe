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
