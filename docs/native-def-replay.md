# 獨立的 client Def Replay 初始化

日期：2026-10-31。這個[新增 adapter](../src/sanguo/native_def_replay.py)只重建 `CardBattleLayer::battleReplayStart` 明確選到的 `initPlayersDef` 分支。既有 [NativeReplayBattle](native-replay.md) 與 [NativeResponseBattle](native-response-producer.md) 的七條 allowlist、程式及歷史證據沒有放寬。它使用凍結 Google Android 0.43.3／102 ELF、完整人工 Replay 和指定更新快取候選 manifest；沒有操作遊戲、讀取帳號或新增實戰 `Verified`。

## 選擇分支需要額外來源

原生 Replay JSON 沒有儲存下列 client manager 欄位。呼叫者必須另外提供兩個原始 signed32 值；不能從「競技」「防守」等名稱猜測：

| 原生欄位 | `battleReplayStart` 的消費方式 |
| --- | --- |
| `ClientInfoManager+0x163c` | 等於 1 時呼叫 Def；等於 4 時繼續讀另一欄 |
| `ClientInfoManager+0x15f0` | 前欄為 4 且此欄為 4，才呼叫 Def；此欄為 11 則是 Expedition，這個入口拒絕 |

直接來源是 `CardBattleLayer::battleReplayStart 0x7c94ac`，選擇片段從 `0x7c960c` 開始，兩個 Def call 在 `0x7c9638/0x7c965c`。函式 bytes/hash、其他尚未閉合路徑與凍結依賴列在[模式初始化來源收據](../evidence/native-mode-initializers-0433-20261031.json)。

這是已經保存到 Replay 的兩側輸入。原始 `onWebCompeteStart` 另有 response `+0x14` 分支：值為 1 時兩側城牆改成 999999，其他值將敵側城牆做原生 float32 ×1.2 再截整；其後才保存 Replay。Def Replay adapter 不重做這項前處理，也沒有宣稱支援該原始 response endpoint。

## 原生輸入與回查

兩側 Card 都由凍結的完整 Replay／BP／Card JSON parser 建立，完整 64-byte vector 在進入初始化前逐 byte 核對。新增路由直接呼叫真正的 `BattleLogic::initPlayersDef 0x9d6e38`，沒有執行普通 `initPlayers` 或替換任何原生指令；兩次 `BattlePlayer` constructor 入口均讀到 `W3=0`。因此原始 Card float AT／HP 保留在輸入，但普通出生 AT／HP 仍由原生配置計算。exp／evolve 及兩個裝備欄透過真正 BattleCard constructor 傳遞並回查，沒有從六欄 `makeInfo` 的預設 0 代填。

`initPlayerInfos 0x9d6f98` 接受真正 `(logic, downBP*, upBP*)`。入口沿用原生兩側 BP、城牆／兵法／gate 回查；兩份 BP 的固定 0x68-byte 本體與列出欄位在初始化前後一致。這項 hash 不含名稱 heap 或 Card vector 指向的 payload；各 Card 的完整 64 bytes 另在 initializer 前逐 byte 核對。原生 start 的入口觀測再核兩側 current/max wall HP 等於已保存 Replay 的 HP。SpecialInfo 用同 VM 的 parsed 物件，非空 down command list 走原生 `setStrategyCommand` 並回查副本及 command mode。

原生 BattleLogic constructor 將 `[-1,-1,-1,80]` 寫入 `+0x2c` 起的四個 int32。這條 client Replay 函式沒有直接呼叫 `setMaxTurn`，所以 adapter 只接受明示 `max_turns=80`，並在真正 start 入口回查 `+0x38`。沒有讓呼叫者任意改 turn limit 後仍稱同一 client 路徑。

下列外部來源仍必須完整提供；缺失或非零均拒絕：BP `+0x60`、每張 Card `u16+0x3a`、SpecialInfo Dialog、RNG 初始 position。完整 14 欄、兩側 strategy metadata、time、初始 tape、SpecialInfo 與 command list 不能省略。入口沿用父類的 finite float32、1–100 非空 tape 與匿名來源限制；錯誤會 poison VM，不能在半初始化狀態繼續讀成功結果。

## 使用方式

```python
from sanguo.game_catalog import RUNTIME_MANIFEST
from sanguo.native_def_replay import NativeDefReplayBattle

battle = NativeDefReplayBattle(library, repository, manifest=RUNTIME_MANIFEST)
battle.load_combat_config()
parsed = battle.parse_replay_json(complete_replay_json,
    excluded_fields=explicit_unrepresented_source_values,
    input_source=attributed_source)
initial = battle.initialize_def_replay(parsed["id"],
    selector_context={"manager_163c": 4, "manager_15f0": 4},
    max_turns=80, input_source=attributed_selector_source)
checkpoint = battle.checkpoint()
result = battle.run(max_steps=7000)
```

上例的 selector 數字只是已知 Def 分支示例；實服來源必須另有來源索引，不能因為要跑 Def 就製造值。checkpoint 只供同一隔離 VM 的原生記憶體及 host observers 精確回復，沒有把初始 Replay 當任意進行中對局 checkpoint。

## 驗證與仍未閉合的模式

[專用測試](../tests/test_native_def_replay.py)共 6 項通過，涵蓋兩個 Def selector、完整 Card／BP、原生兵法 command、非空 SpecialInfo 及空 enemy primary。兩個 Def 人工案例各完成原生 end，並精確重播全部 snapshots 與四類 observations，分別為 65／59 個 microsteps；完整 trace 保存在 `outputs`。同一人工完整 Card 也走凍結普通 `battle_start` 作對照，66 個已暴露 snapshots 全等；比較僅排除隔離 VM 的 `native_instance` 位址。兩條路由使用不同原生入口，即使這個案例的結果相同也不推論所有模式等價。執行數量及結果以[執行收據](../evidence/native-def-replay-20261031.json)為準。

Expedition 的 `initPlayersExpedition` 使用 true stats，且原始 client 先由 `ExpeditionInfo::processPlayerCard 0xa98074` 以第一個相同 CardID 的 carryover Card 向下限制 float AT／HP；它不是依 UID 配對。true constructor 只覆寫 BattleCard current AT／HP 的指定欄位，不能把來源 HP 當 maxHP。這些完整來源及前處理尚未接成新 adapter，仍拒絕。`initPlayersExtends` 同樣 true/true，但單次直接 BL／PLT 掃描沒有找到 client caller；這不證明沒有間接 dispatch，也不產生憑空的 mode 名稱。

本輪只驗隔離原生初始化、人工對局和重播，不驗伺服器合法性、玩家持有、模式獎勵、分數，或真 client 所有 frame 的終止時機。`run` 使用凍結 core 的 microstep／end 判定；原生 effect-entry 或技能名稱輸出不等於已逐技能證明成功與傷害歸因。
