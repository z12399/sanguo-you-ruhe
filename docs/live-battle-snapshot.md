# 實服戰鬥唯讀快照解碼器

更新：2026-10-31，decoder revision3。入口為 [`live_battle_snapshot.py`](../src/sanguo/live_battle_snapshot.py)，原生依據為 [`native-live-structure-0433-20261031.json`](../evidence/native-live-structure-0433-20261031.json)及新增的[position欄位／重編時機](../evidence/native-live-position-layout-0433-20261031.json)。這份工具只解碼已核證欄位，本批沒有讀取帳號、呼叫原生函數、修改遊戲記憶體或消耗戰鬥次數。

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

`library_base` 必須是這份 AArch64 ELF 的頁面對齊載入基址。每次 `snapshot`／`snapshot_logic` 先比對12個指定原始函數的 bytes／SHA（原10個加position的原始讀取／寫入函數），失配即拒絕。沒有獨立的position getter被假造；新增驗證的是實際直接存取`+0x10`的`updatePosition`與`checkCardOnField`。這不是整個 live 檔案的雜湊，也不驗證作用中配置、搜尋路徑或伺服器規則；另一版程式不能僅憑同名套用此 layout。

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

卡牌讀取 template ID、level、stars、blessing1/2、skin、evolve、remaining wait、AT／base AT、HP／HPBase／maxHP、state，以及v3新增的原生`position`。最終 AT 精確重建 getter 的 `signed32([+0x78]+[+0x80])`，保留 addw 溢位；HP、HPBase、maxHP 分別是 `+0x84/+0x88/+0x8c`，不互相代用。技能、狀態、兵法及事件佇列尚未解碼，`coverage.not_decoded` 明示列出。因此 `completed` 不是完整遊戲 checkpoint，也不保證這些欄位足以獨立重播整場戰鬥。

`state.cards[alias].position`直接讀取BattleCard`+0x10`的signed32，納入同一個逐區回讀fence。它和`zones.field`的deque序號是兩種欄位；容器已緊密排列，也可能仍有position1／7等不連續值。解碼器不把dequeindex代填position，不補null，也不臆限0..4；墓地／手牌／離場卡的舊值同樣原樣保留，不能直接當目前UI欄位。

RNG 位於 BattleLogic 內嵌 `+0x108`；position 為 int32，vector begin/end/cap 為其 `+8/+16/+24`。一次讀取整條 tape 並保存原始 byte SHA，輸出依原生 `ldrsb` 轉為 signed8，沒有消耗或重新產生亂數。正常生成值域1..100另用布林欄標示。empty tape、position 等於或超過 tape length 均保留為觀測邊界；超長 position 由下一次非空原生 getter 重設，解碼器不替它執行。負 position 或不成立的 header 則拒絕。

公用結果沒有程序位址、原始 UID、pointer 雜湊或 callback 原文。只有呼叫端明示 `include_private=True` 才另附 `private_diagnostics`，包含根與 alias 對應位址並標 `publishable:false`；該欄只供本機診斷，不得提交 Git 或混入公用收據。本模組沒有讀取任何 UID 欄位。

模型入口也保留raw deque的null及順序；凍結的`NativeBattle.battle_snapshot`舊trace曾過濾null，不能把那份trace改標為已包含空位或完整VM state。v1／v2即使保留deque空位，也沒有讀取原生Card.position；不能把既有實場解碼或前瞻forecast重新標為已量到新欄位。v3只增加可見性，沒有修改戰鬥規則、亂數或既有引擎。

## UI欄位與死亡後重編

原始`CardBattleLayer.updatePosition`在`0x7b2bc4..0x7b2bd8`等處讀Card`+0x10`，以`x=67+126*position`計算場上座標。`BattlePlayer.dieCard`在`0xa0ad04`直接erase死亡指標，沒有立即重編其他存活卡的position；`checkCardOnField`的`0xa0b650`才把state2存活卡依次寫成0、1……，而`execEndPhase`在`0x9d8708/10`呼叫它。

UI的`exec`在原生phase3／4會先返回，不走一般`updatePosition`；死亡移動事件只替該死亡CardSprite排入墓地動畫。當城牆歸零，`playerDie`會立即設定battleEnd；下一次UI exec先檢查end而進結算，未必到EndPhase的重編。因此同一時點可以同時成立：field deque只剩一張且在index0，該卡原生position仍為1，畫面仍在第2格。CardSprite的移動本身另以Cocos延遲／動畫排程執行，不能僅憑某一幀宣稱整個render queue已同步。

第二場holdout的原trace由`[62,25]`於snapshot1066變成`[25]`，snapshot1074仍phase4／next4、城牆0；原尺寸361.8秒幀顯示Card25在index1。這與上述時機相符，並不要求decoder刪掉空位。v2原輸出沒有`+0x10`的讀值，當時的具體position1仍屬依程式及影像所得推論；任何v3事後重跑須另立來源，原forecast與前瞻時間序維持原樣。原尺寸圖片含角色識別，只留本機，不納入Git。

## 一致性與驗證界線

解碼器記錄觀測到的根、場景連結、header、container cell、卡牌欄位、流程旗標與 tape，讀完再逐區重讀。任一 bytes 不同即回 `torn`。這是 **double-read 穩定窗**，不是原子快照；並行變更後恢復原值的 ABA、callback 單次讀取內部撕裂仍可能逃過。若需要對照逐事件 trace，呼叫端還須建立與原生事件邊界的同步證據。

原19項mock測試繼續通過，涵蓋signed32 AT、signed8 tape、跨512項block、null與alias順序、場景／模型兩種locator、變動拒絕、有限重試、讀量與容器預算及私密例外隱去。v3另增4項：緊密deque但非連續position、signed32全邊界及alias只讀一次、position撕裂／明示重試、每次快照新增原函數版本檢查，共23項通過。本批只有人工記憶體測試與只讀靜態核查，沒有新增VM對局或實服快照。

原`c98ebe3b…`結構證據及v2驗收收據維持不變。v1 decoder`2a8452e2…`、測試與文件已保存於`outputs/live-battle-snapshot-v1-20261031/`；v2 decoder`f788b366…`、19項測試與文件新增逐bytes備份於`outputs/live-battle-snapshot-v2-20261031/`，另可由Git ref `133a988`取回。新[position layout證據](../evidence/native-live-position-layout-0433-20261031.json)及[v3驗收收據](../evidence/native-live-battle-position-v3-20261031.json)保存函數SHA、原始來源、失敗界線與23項mock結果。真原生整合與實服校準另有來源才可聲稱通過。
