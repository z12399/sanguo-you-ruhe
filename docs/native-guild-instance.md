# 軍團副本：六個開戰接收端context

本包盤點原包與更新快取候選各20個boss／mode來源：12個魔王、2個軍團邪神、6個軍團副本。此次只閉合軍團副本六個指定context的**給定輸入後接收端轉換**；server敵卡／HP／亂數生成器與完整B層仍未完成。原20筆底帳的歷史來源由[正式收據](../evidence/native-guild-instance-context-20261101.json)保留；[原碼與ABI證據](../evidence/native-guild-instance-context-layout-0433-20261101.json)另存完整bytes／雜湊。

## 真正的身分與時間點

`CardBattleLayer::battleStart`在mode10建立command610的`MessageGuildInstanceStart`，把當時`ClientInfoManager+15d8`寫入request的`+28`。回應consumer `onWebGuildInstanceStart`稍後**重新讀**Client的`+15d8`，以它呼原`GuildInstanceConfig::getInstanceById`。讀同一欄位不代表兩個時間點的值必然相同。

因此目前strict API保留request ID，並另要求`response_time_selected_config_ID`。例如request1100、callback1101，最後取1101的配置；不能用request1100偷補callback。兩個值的真實採集與request／response配對關係仍是外部輸入，不冒稱本包已讀實機或認證server事件。mode10是request分支來源，不把callback另加一個未見於原碼的mode檢查。

六個真正ID是**1100–1105**，不是XML第一至第六列的序號1–6：

| ID | 原配置baseHP | bossPos | limitTurn → 原生上限 |
| --- | --- | --- | --- |
| 1100 | 5,000,000 | 4 | 40 → 80 |
| 1101 | 7,500,000 | 4 | 40 → 80 |
| 1102 | 10,000,000 | 4 | 40 → 80 |
| 1103 | 15,000,000 | 4 | 40 → 80 |
| 1104 | 20,000,000 | 0 | 40 → 80 |
| 1105 | 50,000,000 | 0 | 40 → 80 |

表中的baseHP／bossPos僅保留原配置，**不供應本次runtime覆寫值**。真正callback讀選中config的`+38`，正值才左移一位，交原`setMaxTurn`。本選定域六列全為40；未改XML造非正值或溢位測例，也沒有用fallback80補未知。

## response是最後卡牌來源

真正consumer把response的`+14/+18/+1c`依序交給`initPlayers`三個int；完整敵方`BattlePlayerInfo+1f0`、其中`vector<Card>+238`和`BattleRandInfo+258`亦由response取得。現有凍結`NativeResponseBattle`負責原生Socket parser、完整body往返、64-byte Card vector與BP／兵法／tape回查；新wrapper只加入原生config選擇與回合上限來源，沒有重寫這些機制。

新人工差分故意使兩邊不同。選中1100的XML候選為五張卡、bossPos4、baseHP500萬；明示response則只有一張Card220 Lv3★1、Rune6756，position0、gate7777、HP222。原生初始化得到AT131、currentHP／HPBase222、MaxHP720，且保留原技能950／876／953與6756。敵城牆2500也是response BP欄，沒有套XML候選。這是真正原生接收路徑的人工反例，不是說server實際會發這種組合，也未驗帳號持有或裝備合法性。

## strict入口與版本

正式入口是`src/sanguo/native_guild_instance.py`，與已審`guild_instance_context004.py`逐byte相同：

```python
from sanguo.native_guild_instance import GuildInstanceContextBattle
```

先呼`load_combat_config()`、`load_guild_instance_context()`，再以明示來源交完整request與response；`initialize_guild_instance`的`response_time_selected_config_ID`必填。這是接收端API，不會從XML生成server回應。

1. 原生`GuildInstanceConfig`建構／XML load後，逐筆原getter核對六列及source manifest；只支援這六個實際ID。
2. 完整request body含command610，以原writer／parser逐byte往返；`+20`的u16與`+24`的i32原值保留，尚不命名。
3. request token加入每instance的UUID issuer和完整bodyhash，避免不同VM的同序號誤配。此UUID是host觀測token，不是帳號UID，不消耗BattleRandInfo。
4. 開戰必須有本instance的request／response token、callback當時ID、玩家卡／城牆／兵法及明示來源。synthetic pair不能重標external；來源標籤仍不是認證。
5. generic初始化入口明確拒絕；原生maxTurn setter後及start前回查80。未解或失敗不得產生可用戰果，需還原已知checkpoint。

此wrapper使用另外建構的原生72-byte GuildInstanceConfig實例，未操作Cocos場景或真Client singleton。它依原callback指令串接已證helper與相同ABI，不宣稱在VM跑了完整UI callback。

## 新證據與保留的失敗

`guild-native-run003`實際綁定**adapter002／runner003**：兩配置共12列原生配置回查、12組完整request codecs、40個被拒絕且無可用battle的負例，以及1個新人工差分輸入67微步到原生終局、再CP一次精確相等，共2次終局。完整Card來源、BP、tape、tuple與原技保留。保存的snapshots／events／效果紀錄相等不等於全VM記憶體或逐PC追蹤。

current004在此之後只加host token身分與獨立callback ID輸入。12項純測試驗跨issuer／不同body、缺失與不合法callback ID、request1100／callback1101的真配置選擇；也證明stable1100時交給凍結NativeResponse的完整參數與實跑002相等。原load／codec／算術／`_call`函數AST不變；不將舊native run改標成current004跑過，也未為host delta重跑終局。新API的callback不同值分支只有來源／純controller證據，沒有另一場真native終局。

run001因缺少`strcasecmp` import停止，0個新context／對局。新增依賴只實作ASCII C字串的大小寫比較，遇NUL停止、前綴／正負順序正確，非ASCII拒絕，並且只允許`GeneralRewardInfo.load`的28個原callsite、只在Guild XML load期間使用。不是常數0，也不是遊戲效果替代。原包和候選各實際1530次輸入都是公開XML tag／type literal（如Card、Inscription、Gold），全域由收據列出；6項依賴純測試另與系統C runtime比對16,384個ASCII字元pair。

run002原生已讀出1100–1105，但我預註冊誤以序號1–6作預期而停止，沒有request／對局。原失敗及六列回查完整保留；新程序為繼續request／對局而重載，不把重載當額外覆蓋。純QA004另有`cls.run`遮蔽unittest方法的錯誤，舊source／log保留；005更名後11項通過，006增加stable-selector參數等價，12項通過。以上均未改舊成功包、原ELF或shared core。

## 仍需外部來源

實際server Card／rune／evolve、三個覆寫int、BP／兵法／tape、callback-time selector、事件配對與認證均不由這六份XML產生。其他12魔王與2軍團邪神的context亦不借用此映射。積分、額外模式效果、獎勵與server結算不在本切口；完整20模式與B層分子維持不升。

本批只用離線原生VM、靜態原碼與純測試，沒有ADB、UI、實機帳號或Git操作。所有新文字／metadata與舊raw保持分開。

## 正式提升與可攜純回歸

正式提升保留原生實跑002、runner003與current004三個來源時期。[歷史002 adapter](../evidence/native-guild-instance-fixtures/native-adapter002.py)及[人工對局／CP原始gzip](../evidence/native-guild-instance-fixtures/accepted-divergence-and-CP.json.gz)均逐byte複製；[配置與request紀錄](../evidence/native-guild-instance-fixtures/config-and-request-records.json)只摘錄原值並保留原來源索引。[正式12項純測試](../tests/test_native_guild_instance.py)只改import與fixture定位，核對既有資料、跨issuer與雙時間ID前置條件；沒有為移位重跑原生VM或對局。
