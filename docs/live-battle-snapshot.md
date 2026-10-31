# 實服戰鬥唯讀快照解碼器

更新：2026-10-31。入口為 [`live_battle_snapshot.py`](../src/sanguo/live_battle_snapshot.py)，原生依據為 [`native-live-structure-0433-20261031.json`](../evidence/native-live-structure-0433-20261031.json)。這份工具只解碼已核證欄位，沒有讀取帳號、呼叫原生函數、修改遊戲記憶體或消耗戰鬥次數。

## 接口

```python
from sanguo.live_battle_snapshot import LiveBattleSnapshot, SnapshotBudgets

# 由呼叫端提供有權讀取的程序介面。必須精確回傳 n bytes。
# 此模組不包含 ADB、/proc、帳號登入或權限取得程式。
decoder = LiveBattleSnapshot(
    memory_reader, library_base,
    budgets=SnapshotBudgets(
        max_scene_nodes=2048,
        max_children_per_node=512,
        max_deque_items=512,
        max_cards=1024,
        max_tape_bytes=262144,
        max_read_calls=24000,
        max_read_bytes=4194304,
        max_retries=2,
    ),
)
result = decoder.snapshot(retries=0)
```

對同一份已凍結程式的離線原生模型，可以明示傳入呼叫者所持有的 `BattleLogic*`：

```python
model_decoder = LiveBattleSnapshot(
    lambda address, count: bytes(native.oracle.uc.mem_read(address, count)),
    native.oracle.BASE,
)
model_view = model_decoder.snapshot_logic(native.logic, retries=0)
```

兩個入口共用同一個欄位／容器解碼函數、版本指紋、讀量預算、匿名 alias 與回讀 fence。`snapshot_logic` 不建立或讀取虛構的 Cocos 根，結果明標 `locator="explicit_model_logic_pointer"`、`kind="read_only_model_logic_snapshot"`；它沒有聲稱已從實服場景定位。原 `snapshot` 仍沿真實場景樹定位，另標 `locator="cocos_scene_graph"`。兩者的 `state` schema 相同。

`library_base` 必須是這份 AArch64 ELF 的頁面對齊載入基址。每次 `snapshot` 先比對10個指定原始函數的 bytes／SHA，失配即拒絕。這不是整個 live 檔案的雜湊，也不驗證作用中配置、搜尋路徑或伺服器規則；另一版程式不能僅憑同名套用此 layout。

| status | 意義 |
| --- | --- |
| `completed` | 場景入口已定位唯一戰鬥層，或模型入口使用明示的有效 logic 指標；列出的欄位及所有觀測區域在回讀檢查時一致，才提供 `state`。 |
| `not_battle_scene` | 全域根尚未建立、沒有 runningScene，或有界場景樹中沒有戰鬥層；根與樹亦經回讀。 |
| `torn` | 讀取期間有區域改變，限定重試次數已用完；不提供部分 `state`。 |
| `error` | 程式版本失配、讀取失敗、資料結構不成立、循環／多個戰鬥層、超預算或戰鬥尚未初始化；不提供 `state`。 |

只有撕裂會依明示 `retries` 重試，錯誤不會自動換根或掃描其他記憶體。所有嘗試共用總讀取次數與 bytes 預算；重試不能重設預算。callback 例外只回固定錯誤碼，避免把程序位址或私密內容帶進公用輸出。

## 已核證的根與容器

```text
[library_base + 0x127a1a0] → CCDirector
[director + 0xb8] → runningScene
有界 BFS 走 CCNode children
    primary vptr == library_base + 0x1162038 → 唯一 CardBattleLayer
[battle_layer + 0x1d8] → BattleLogic
```

`CCDirector.sharedDirector` 直接讀寫該全域指標；`setNextScene` 將 nextScene `+0xc0` 寫入 runningScene `+0xb8`。`CardBattleLayer` constructor 的 GOT relocation 指向 `_ZTV15CardBattleLayer`，其 address point 為 vtable `0x1162028 +16`，並由 constructor 寫入物件第一欄。`onBtnStrategyOK` 讀取 layer `+0x1d8` 後呼叫 `BattleLogic.getPlayerDown`。因此定位由真實根及結構連結構成，沒有 heap 搜尋或猜測候選 pointer。

`CCNode+0xb8` 為 CCArray 指標；CCArray `+0x18` 指向 ccArray，其 `+0/+4/+8` 分別為 uint32 count、capacity 與 child pointer array，stride8。循環／共享 child、null child、count 超容量及超預算都會拒絕，不從多個戰鬥層中任選一個。

down/up player 位於 BattleLogic `+0/+8`。四個 raw deque 位於 player `+0x8/+0x38/+0x68/+0x98`，依序為 deck／hand／field／grave。每個 pointer block 有512項，每項8 bytes；使用 deque start／size、active map 邊界及 split-buffer allocation 邊界驗證後讀取。保留原容器順序與 null，不套用 `getAllCardsInField` 的 state2 過濾，也不把四區宣稱為通用的所有卡牌登錄表。

## 公用 state

`state` 提供原生 turn、phase、next phase、max turn、current side、六個判勝／流程旗標、雙方城牆 current/max HP、四區的卡牌 alias、卡牌欄位，以及完整 RNG tape。card alias 為單次快照內的 `card-0001` 等序號，相同物件跨區出現時共用 alias；下一次快照重新編號，不能當跨快照持久身分。

卡牌讀取 template ID、level、stars、blessing1/2、skin、evolve、remaining wait、AT／base AT、HP／HPBase／maxHP、state。最終 AT 精確重建 getter 的 `signed32([+0x78]+[+0x80])`，保留 addw 溢位；HP、HPBase、maxHP 分別是 `+0x84/+0x88/+0x8c`，不互相代用。技能、狀態、兵法及事件佇列尚未解碼，`coverage.not_decoded` 明示列出。因此 `completed` 不是完整遊戲 checkpoint，也不保證這些欄位足以獨立重播整場戰鬥。

RNG 位於 BattleLogic 內嵌 `+0x108`；position 為 int32，vector begin/end/cap 為其 `+8/+16/+24`。一次讀取整條 tape 並保存原始 byte SHA，輸出依原生 `ldrsb` 轉為 signed8，沒有消耗或重新產生亂數。正常生成值域1..100另用布林欄標示。empty tape、position 等於或超過 tape length 均保留為觀測邊界；超長 position 由下一次非空原生 getter 重設，解碼器不替它執行。負 position 或不成立的 header 則拒絕。

公用結果沒有程序位址、原始 UID、pointer 雜湊或 callback 原文。只有呼叫端明示 `include_private=True` 才另附 `private_diagnostics`，包含根與 alias 對應位址並標 `publishable:false`；該欄只供本機診斷，不得提交 Git 或混入公用收據。本模組沒有讀取任何 UID 欄位。

模型入口也保留 raw deque 的 null／空位與位置；凍結的 `NativeBattle.battle_snapshot` 舊 trace 曾過濾 null，不能把那份 trace 改標為已包含空位或完整 VM state。新 observer 只增加已解欄位的可見性，沒有修改戰鬥規則、亂數或既有引擎。

## 一致性與驗證界線

解碼器記錄觀測到的根、場景連結、header、container cell、卡牌欄位、流程旗標與 tape，讀完再逐區重讀。任一 bytes 不同即回 `torn`。這是 **double-read 穩定窗**，不是原子快照；並行變更後恢復原值的 ABA、callback 單次讀取內部撕裂仍可能逃過。若需要對照逐事件 trace，呼叫端還須建立與原生事件邊界的同步證據。

原13項 mock 測試繼續通過，涵蓋 signed32 AT、signed8 tape、跨512項 block、null與alias順序、無戰鬥場景、循環／歧義、root／phase／RNG／卡值／header變動、有限重試、讀量與容器預算、畸形空 deque、保留 capacity 的空 deque、錯程式 bytes、short read、typed memoryview 及私密例外隱去。新增6項模型入口測試驗 graph／direct 的 state 完全相同、無場景的多步存根、無 Cocos 根讀取、無效指標不觸發IO、撕裂拒絕及版本／預算檢查，共19項通過。

獨立審核已逐項重算10個原始函數的 ELF bytes SHA；本次沿用 `c98ebe3b…` 的原生結構證據，沒有改寫。原 decoder `2a8452e2…`、測試與文件逐 bytes 保留於 `outputs/live-battle-snapshot-v1-20261031/`，模型 locator 的新版驗收另存 `evidence/native-live-battle-locator-v2-20261031.json`。這些是軟體與 layout 證據；本次新增API只使用人工記憶體測試，真原生整合與實服校準另有來源才可聲稱通過。
