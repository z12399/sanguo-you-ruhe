# 裸 Replay wire：完整欄位與單一普通初始化

本入口以同一份 Google 0.433 ELF 的原生 `BattleReplay.create/parse` 建立、讀回及重寫**裸 Replay body**。它沒有 response command/header，也不是攔截到的伺服器封包。兩場人工資料已完成 ordinary false-stats 戰鬥及 checkpoint 重跑；這項結果不擴張舊七條 response/JSON route，也不代表魔王、Def、Expedition 或任意進行中戰鬥已能由此入口重建。

程式為 [native_wire_replay.py](../src/sanguo/native_wire_replay.py)，測試為 [test_native_wire_replay.py](../tests/test_native_wire_replay.py)。來源及執行收據見 [native-wire-replay-20261031.json](../evidence/native-wire-replay-20261031.json)；欄位靜態證據見 [native-replay-extra-fields-layout](../evidence/native-replay-extra-fields-layout-0433-20261031.json)。既有 [JSON Replay](native-replay.md)、[response producer](native-response-producer.md) 與其歷史收據保持原範圍。

獨立審核後的 [converter 匿名域 v2 更正](../evidence/native-wire-replay-anonymous-converter-v2-20261031.json) 應與原生執行收據並讀：原 run003 七項測試／兩場原生戰鬥仍綁舊 source；新 source 只將既有 backend compact-ordinal 檢查提前到純 snapshot converter，避免它在後端拒絕前就回傳「anonymous」標籤。另跑四項 pure tests，沒有假稱重跑原生戰鬥；v1 四檔原 bytes 已保留。

## 能表達的來源

新 typed source 明確提供以下欄位，缺值即拒絕，不用零補齊：

| 來源 | 保存與回查 |
| --- | --- |
| 兩份 BattlePlayerInfo | name、六個原 JSON 數字、完整 Strategy、所有有序 Card，以及 signed32 `+0x60` |
| 每張 Card | 十四個已命名 JSON 欄位與 raw unsigned16 `+0x3a`；evolve/exp 不改寫 |
| SpecialInfo | Dialog、ExtraCard、VictoryCondition；非零 Dialog 保存到原生 runtime SpecialInfo，但不執行 UI 對話流程 |
| DateTime | 八個 raw signed16，包括 weekday/year_day；不從六個日期欄位推算末兩值 |
| RNG | 完整 tape；來源 position 另列 metadata，原生 wire 不保存 position |
| strategy commands | 原生有序 signed32 list，初始化前後回查及 down-side command mode 回查 |

`Card+0x3a` 有實際 UI 動畫 consumer，但其業務名稱仍未知；`BP+0x60` 不因普通初始化未讀而被宣稱全域無用。Dialog 也有真 UI consumer，只是本批離線核心沒有執行該 UI。Card 的 `+0x3c..3f` 四 bytes 不在原生 Card wire 中：**沒有重建 live 64-byte object 尾部**。此 VM 裡「parsed Card vector 到 runtime input vector 的完整 64-byte 相等」是另外一個內部複製檢查，不能替代 live object 相等。

RNG 的來源 position 可以非零或明示未知。新 writer 能先回查來源 position=2，而原生 writer 只輸出 tape；讀回得到 position=0，普通初始路徑亦原生 reset0。收據將來源宣告與 wire 解碼位置分開保存。這不是從 position=2 繼續執行，也不提供 resume。

## 原生與 host 邊界

`build_wire_body` 先以真正 `CCComAttribute`／RapidJSON 與 `BattleReplay.parseFromJson` 建立其確實支援的來源圖，再只於**自己建立的來源 fixture** 填入明示的 BP60、Card3a、Dialog、來源 RNG position、兩個額外時間 short。隨後逐欄回查完整 typed source；不同即失敗。沒有 host 建造假的 RapidJSON DOM、改 runtime BattleCard HP，或把來源 raw attack/hp 偷換成實戰數值。

原生 writer 產生 derived anonymous body；新 parser 要求全 body consumed，且原生再寫一次必須逐 byte 相等。之後完整十四欄 Card、兩 BP、SpecialInfo、wall、strategy 與 command 再經原生 consumer 回查。初始化前後重新序列化整份來源 body，檢查其 wire 欄位圖沒有被初始化修改。這仍不是任意不可信封包的安全性證明：有明示 body、Card、list、tape 與指令預算。

來源 Card 的整數／浮點域沿用目前 full-player validator：正 ID/level/star、非負其餘已命名養成整數，以及可用於 signed32 轉換的 finite float32。這是本版入口的支援域，不是玩家合法性判定；本批 false-stats 原生 constructor 會重算基礎 AT/HP，不採 raw float 作 carryover。真玩家持有、養成上限、日曆有效性、其他 mode 與 server 規則仍未由本入口證實。

原核心、player、boss、response 與 JSON replay source 全部 hash 綁定且未改。任何 parser、完整來源回查、route 或 native 執行失敗都會 poison VM；不可在半完成狀態繼續接受結果。

## API

```python
from sanguo.native_wire_replay import NativeWireReplayBattle, wire_source_from_snapshot

battle = NativeWireReplayBattle(library, repository, manifest=manifest)
battle.load_combat_config()
bound = wire_source_from_snapshot(
    completed_public_snapshot,
    name_aliases={"down": "anonymous-1", "up": "anonymous-2"},
    input_source={"kind": "anonymized_live_replay", "identifiers_anonymized": True,
                  "description": "明示的來源、版本與匿名化範圍"},
)
body = battle.build_wire_body(bound["wire_source"], input_source=bound["input_source"])
parsed = battle.parse_wire_replay(
    body, name_aliases={"down": "anonymous-1", "up": "anonymous-2"},
    source_random_position=bound["wire_source"]["wire_fields"]["source_random_position"],
    input_source=bound["input_source"],
)
```

這段到 codec 為止。只有另外有來源證明的**普通初始 Replay**，才可明示呼叫 `initialize_wire_replay(token, route="ordinary_initial_replay", max_turns=80, input_source=...)`。完整 body 本身沒有 boss tuple；不得丟掉原本有來源的 tuple，改走普通路徑後還聲稱魔王終局一致。原 `initialize_from_replay` 在新類別中拒絕，以免混入舊 JSON 入口。

`wire_source_from_snapshot` 只接受完成的公開匿名 snapshot，要求八個 raw time short 且與原六鍵投影一致；舊六欄 capture 缺 weekday/year_day 時仍拒絕。Card、Strategy、player、server 的 live identifiers 分別要求緊密匿名 ordinal，零保留原特殊值。名字由 caller 明示匿名 alias；不讀裝置、帳號或網路。這個轉換不表示此前漏讀的時間值已在當時存在，也不把新 derived body 說成當年捕獲的真封包。

## 這批驗證的邊界

兩場人工來源皆含 BP60=-37/1234、Card3a=1/65535、Dialog123、source RNGposition2、完整八時間欄位及 command。第二場另含原生 ExtraCard/VictoryCondition，並用負的 raw weekday/year_day 證明保存而非日曆回填。兩場各自完成 ordinary false-stats 原生戰鬥，再從 start checkpoint 重跑；完整暴露 snapshots 與四組觀測相同。這不是整個 native VM 的逐 byte 證明，也不把可見技能入口計數當每個 effect 成功。

負測試包括 writer 和 wire parser 的 NaN/Inf、截斷／trailing body、alias 不符、缺欄、非匿名 live UID、錯誤 route／maxTurn。非零 metadata 不是支援 boss 或其他 mode 的通行證。沒有重新標記原 trial001/trial002 的預測、校準或已讀欄位。
