# 完整初始Replay到原生對局

日期：2026-10-31。這個[統一入口](../src/sanguo/native_replay.py)接收兩側完整、已匿名的初始資料，在同一VM執行真正RapidJSON、`BattleReplay::parseFromJson`、`BattlePlayerInfo::parseFromJson`及`Card::parseFromJson`，再交原始戰鬥程式。它重建初始輸入，沒有把戰鬥中的局部快照冒充完整checkpoint。

[原生證據與測試收據](../evidence/native-replay-0433-20261031.json)分開記錄程式綁定、人工對局、失敗探查及未支援欄位。使用凍結Google Android0.43.3／102的ELF與更新快取候選manifest；沒有帳號、封包、AVD或資源操作，沒有新增實戰`Verified`或玩家策略推薦。

## 已還原的JSON形狀

所有鍵都由原生`createToJson`與`parseFromJson`對照取得。Python只編碼普通JSON文字；真正Document／Value／allocator仍由原生CCComAttribute constructor與parser建立，沒有手工構造RapidJSON ABI。

| 原生producer | JSON鍵與原生位置 |
| --- | --- |
| `BattleReplay.createToJson 0x9cf8c4` | `playerinfodown`（`+0`）、`playerinfoup`（`+0x68`）、`randinfo`（`+0xd0`）、`specialinfo`（`+0xf0`）、`time`（`+0x140`）、`turnofstrategy`（`+0x128`） |
| `BattlePlayerInfo.createToJson 0x9d95e0` | `name`、`playerid`（`+0x18`）、`level`（`+0x1c`）、`icon`（`+0x20`）、`hp`（`+0x24`）、`strategystartturn`（`+0x28`）、`serverid`（`+0x2c`）、`strategy`（`+0x30`）、`card`（`+0x48`） |
| `Strategy.createToJson 0xa518dc` | `uid`、`id`、`level`、`exp`、`locked`；後者為unsigned16整數 |
| `Card.parseFromJson 0x9d40d8` | [完整14欄](native-player-initialization.md)，包含exp／evolve／獨立銘文與符文 |
| `BattleRandInfo.createToJson 0xa525f0` | `vectorrandom` |
| `BattleSpecialInfo.createToJson 0xa145a4` | `listextracard`、`listvictoryconditon`；後者保留原生拼字 |
| `ExtraCard.createToJson 0xa12580` | `downplayer`、`cardid`、`cardlevel`、`cardstar`、`cardins`、`cardrune`、`cardskin` |
| `VictoryCondition.createToJson 0xa13170` | `downplayer`、`type`、`value` |
| `DateTime.createToJson 0xa9ac38` | `year`、`month`、`day`、`hour`、`minute`、`second`，依序讀六個signed16；不推論日曆合法性 |

BP的`playerid`與`serverid`有明確識別含義，不能當不明整數原樣公開。公開decoder在分開namespace中匿名化這兩欄、Card UID及Strategy UID，0保留0；同一Card UID跨兩側保持一致。原名稱不讀取，轉換時由呼叫者提供匿名標籤。入口會對live來源檢查匿名ID為緊密ordinal，不能將原UID或UID雜湊塞入模型。

## 沒有以缺值補零

原生JSON本身沒有BP`+0x60`、Card `+0x3a`、SpecialInfo Dialog及RNG position。入口額外要求以下來源值全部明示：

```python
excluded_fields = {
    "side_0x60": {"down": 0, "up": 0},
    "card_u16_0x3a": {"down": [0], "up": [0]},
    "dialog_id": 0,
    "random_position": 0,
}
```

以上僅是人工例子；每個0必須來自輸入，不能替未知欄位代填。任一欄缺失或非0即阻擋；解析後還會核原生constructor／parser產生值與來源相等。下一步可另接原生socket Replay路徑支援非零變體，本版沒有直接寫記憶體假裝這些欄已經過parser。

此凍結入口的時間只保留原生 JSON 的六個signed16鍵，並非完整原生 DateTime。新[布局證據](../evidence/native-replay-extra-fields-layout-0433-20261031.json)確認`+0x0c/+0x0e`另為weekday／year_day兩個signed16，原生wire寫入全部16 bytes；先前將尾四bytes稱為對齊區的說法已更正。新[Replay decoder](live-replay-snapshot.md)直接保存八欄raw值，但這個既有JSON bridge仍只輸出`time.json_fields`六鍵投影，不由六鍵推算、回填或聲稱保留另外兩欄。舊文件bytes與舊capture維持歷史內容，未重標當時的採集範圍。

RNG本版仍須明示非空1–100 tape及起點0。新證據另確認原生初始Replay的`setCardBattleRandInfo`最後會呼叫`resetPosition`，wire parser也重設0；這是該初始路徑的行為，不能將已消耗的遊戲中RNG位置重設後宣稱同一場進行中對局重播。新wire bridge或其他非零欄位範圍尚未在本入口啟用。

## 真正的初始化與回查

`NativeReplayBattle`合併凍結的完整玩家及魔王adapter。每張Card由原Replay JSON parser建立，64-byte原物件保留到兩側vector；`makeInfo`只建立一次性物件驗證六個配置識別欄位，沒有取代原Card或丟掉exp／evolve。

兩側vector在進入`initPlayers`前逐byte比較並記錄SHA；原生BattleCard完成後，再逐側核完整識別欄、exp／evolve及城牆／兵法，並回讀原生AT／HP與技能向量。即使採用明確的class初始化入口繞過父類方法，也會在start之前補做完整玩家檢查。`initPlayerInfos`真ABI為`(logic, downInfo*, upInfo*)`，一次消費兩側parsedBP；不是side布林參數。

SpecialInfo直接使用同VM原生parsed物件，僅套用一次。空敵方primary可由明示ExtraCard補足，仍由凍結base核場上數量、六欄、state2及特殊勝負條件。支援三種獨立boss tuple的既有原生consumer；maxHP／HPBase／currentHP的區別沿用[魔王審計](native-boss-initialization.md)，沒有從XML baseHP補response值。

只有呼叫者明示的七種false-stats路由可啟動；`max_turns`與boss tuple皆為必填外部決策，普通路由須明示`boss_initialization=None`。這些路由的普通出生AT／HP使用原生配置getter，JSON float只保持來源值；輸入域允許finite float32，解析後逐欄不符就拒絕；NaN／Inf拒絕。Expedition／Def／Extends及其他carryover路徑仍阻擋。

## 兵法指令使用原生consumer

`CardBattleLayer.battleReplayStart`在來源`turnofstrategy`非空時，呼叫down側的`BattlePlayer::setStrategyCommand 0xa1064c`。本入口使用同一setter，回查command-mode與整份副本，並確認來源list未被修改；空list維持原生auto模式。

`execStrategy 0xa0b328`先檢冷卻，再檢command front是否等於目前internalTurn，符合才pop並執行。沒有在Python排程或把UI回合當internalTurn。本輪普通auto人工案例實際記錄一次internalTurn5；將`[5]`作來源command重播後，原生也只在5施放一次。較早任意指定`[3]`的測試未施放；該原始trace與失敗測試保留，不能把任意指令時間當可合法施放的保證。

## 使用入口與限制

```python
prepared = replay_json_from_snapshot(public_initial_replay,
    name_aliases={"down": "anonymous-down", "up": "anonymous-up"},
    input_source={"kind": "anonymized_live_replay", "identifiers_anonymized": True,
                  "description": "指定公開匿名Replay來源索引"})
battle = NativeReplayBattle(library, repo, manifest=RUNTIME_MANIFEST)
battle.load_combat_config()
parsed = battle.parse_replay_json(prepared["native_replay_json"],
    excluded_fields=prepared["excluded_fields"], input_source=prepared["input_source"])
initial = battle.initialize_from_replay(parsed["id"], route=explicit_route,
    max_turns=explicit_max_turns, boss_initialization=explicit_boss_or_none,
    input_source=prepared["input_source"])
result = battle.run(max_steps=explicit_step_budget)
```

初始Replay decoder只提供它真正保存的來源，沒有帶mode、maxturn或boss tuple；這些仍須另從場景／原生控制欄位及已證producer取得。不得拿戰鬥中的BattleCard局部面板替代完整Card14或用名稱猜造型／銘文。

本輪11項測試通過，包含6項純輸入／匿名bridge邊界及5項真ELF測試方法；6場正向對局涵蓋普通、原生command、空primary／SpecialInfo及三boss tuple，均完成原生終局並在battle checkpoint重播相等。此處沒有宣稱從配置checkpoint完整重建的第二次執行，也沒有真實對局校準。來源不足、未知import、欄位不符、原生讀回失敗或超預算都停止，失敗VM須恢復原checkpoint才能繼續。
