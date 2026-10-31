# 開戰 response 到最終敵方 Card

適用：凍結 Google 國際客戶端 0.43.3／102 的原生程式；原包與更新快取候選各自驗證。這是接收端與離線人工輸入的模型，沒有取得或認證當前伺服器封包，也沒有重建伺服器的關卡生成器。

## 已接通的真正 producer

`src/sanguo/native_response.py` 接受**已解壓、包含 command 的完整 message body**。真正的 `SocketPackageIn`、`MessageReturn…Start::parse`、`BattlePlayerInfo::parse` 及 `Card::parse` 在隔離 AArch64 VM 中執行。它不是把 legacy `CardLevelInfo` descriptor 當作最終卡牌。

| kind | 原生開戰 consumer | response 敵方 Card vector |
| --- | --- | --- |
| `battle_start` | `onWebBattleStart` | `+0x70` |
| `tower_start` | `onWebTowerStart` | `+0x70` |
| `smash_start` | `onWebSmashStart` | `+0x70` |
| `rog_start` | `onWebRogStart` | `+0x70` |
| `boss_start` | `onWebBossStart` | `+0x238` |
| `guild_boss_start` | `onWebGuildBossStart` | `+0x230` |
| `guild_instance_start` | `onWebGuildInstanceStart` | `+0x238` |

例如普通開戰 `0x7bcbd4` 直接複製 response `+0x70` 的 `vector<Card>`；`MessageReturnBattleStart::parse` 在 `0xa5cebc` 把 response `+0x28` 交給 `BattlePlayerInfo::parse`，後者在 `0x9d9514` 呼叫 `Card::parse`，把完整 Card 放入自己的 `+0x48` vector。這些位址彼此閉合，無需假設 descriptor 何時被 client 轉成 Card。

Tower／Smash／Rog 的建構子有自己的 command：563、1403、1603；原生 vtable 的 writer/parser 確實指向 `MessageReturnBattleStart` 的方法。每次構造均回查 vtable，並非僅因佈局相似就借用 parser。

## rune 與完整 Card 欄位

`Card::create`（`0x9d2fcc`）與 `Card::parse`（`0x9d30d8`）逐欄對稱。wire Card 是60 bytes，原生物件是64 bytes，兩者不能按相同 stride 讀取。

| 序列順序 | 原生物件欄位 |
| --- | --- |
| 8 bytes | `+0` uid |
| 六個4 bytes | `+8` id、`+c` attack float32、`+10` hp float32、`+14` level、`+18` exp、`+1c` stars |
| 2 bytes | `+38` |
| 六個4 bytes | `+20` bless、`+34` lucky、`+24` inscription、`+28` rune、`+2c` skin、`+30` evolve |
| 2 bytes | `+3a` |

JSON 中的欄位名稱由另一份原生 JSON 證據綁定；本 adapter 也保留未解釋的原始 offset。`rune` 是收到之最終 Card 的獨立4-byte欄位。legacy XML loader 沒讀 nested rune，不能推出 runtime 也沒有 rune，更不能用 XML 旁邊的值補成伺服器結果。

人工 fixture 的 Rune6708 經原生 socket parser 進入 `Card+0x28`，原64-byte Card vector 再原樣進入 `initPlayers`，並使原生初始 AT 大於同卡無 rune 的基準。這證明這條資料路徑與指定參數生效，沒有推定帳號持有或裝備合法性。

## 原生 serializer、parser 與完整回查

`create_response_fixture()` 只接受 `synthetic_offline_fixture`。資料先放進由真正 C++ 建構子初始化的物件，再由原生 `Message::create` 寫 body。沒有按猜測的封包順序手工組 bytes。非必要 RoleBase／header 等欄位保留建構子預設，明標為人工輸入；玩家側仍須另外提供，不把這些預設當成真實玩家狀態。

`parse_response_body()` 會：

1. 執行原生 `SocketPackageIn` 建構子，以 body-only 模式避免混淆壓縮／傳輸層。
2. 用原生 `read()` 消耗 command，再執行對應 message 的完整原生 parser。
3. 要求 command 正確、result code 成功、整個 body 恰好讀完。
4. 把解析後物件再交原生 `create`，要求**整份 body 逐 byte 相等**，包括 RoleBase、Card、兵法、RNG、特殊條件及 header。
5. 要求每張 Card 的 attack／hp 都是有限 float32；NaN、正無限與負無限全部阻擋並使該 VM 失效，必須還原已知 checkpoint 才能繼續。
6. 保留 native Side／Strategy／Card 欄位、tape 與來源，給出本 VM 才能使用的 owned response token。

`initialize_from_response()` 使用**解析所得的實際64-byte Card 物件**，不以六欄重建並丟棄 uid、exp、evolve、float 等尾欄。原生入口前的 Card vector 與來源 vector 再做 byte hash 相等檢查。城牆與兵法經真正 `initPlayerInfos` 消費並回查；三種魔王 tuple 則由原生解析後欄位直接交既有魔王 adapter。

SpecialInfo 使用同一 VM 的已解析物件，交原生 `setCardBattleSpecialInfo` 一次；凍結 base adapter 自己的預置卡／空牌庫回查繼續運作。預置卡六欄與 state2、特殊條件及 Dialog 都回查；即使 primary vector 空、敵方只由 SpecialInfo 供給，也有真原生整合案例。沒有以假 manifest 路徑或重複加入 ExtraCard 繞過前置檢查。

## float stats 與模式範圍

這七條已綁定 consumer 全走 `BattleLogic::initPlayers`（`0x9d6c88`）。該函數兩次呼叫 `BattlePlayer` 建構子前均 `mov w3,wzr`，所以 `BattleCard` 的 stats bool 為 false：保留收到的 attack/hp float32，但由原生 base getters 計算初始數值。唯讀指令 hook 也在實際執行中回查兩次 W3 均為0。

另一個人工 Card 故意帶 attack=12345.75、hp=54321.75：socket roundtrip 保留兩值，但這七路的 runtime 不把它們當初始 AT／HP。這不能外推成所有模式都忽略 float stats。`initPlayersExpedition`、`initPlayersDef`、`initPlayersExtends` 不在此 adapter 的可執行路由，尤其 Expedition 還有額外玩家卡 carryover producer，沒有用普通 false 分支冒充。

有限 float32 的最大正值與最小負值也可原樣保存；在上述明確的 false 路由中仍由 base getters 計算 runtime 數值。這是 raw 欄位保存範圍，不表示那些原始數值是合法伺服器養成值。非有限值則在發出 parsed response token 之前拒絕，避免可用結果與 JSON 收據夾帶 NaN／Infinity。

## 呼叫與限制

```python
battle = NativeResponseBattle(library, repository, manifest=manifest)
battle.load_combat_config()
parsed = battle.parse_response_body(kind, uncompressed_body_bytes,
    input_source={"kind": "explicit_external_body", "source_ref": "本機來源索引"})
battle.initialize_from_response(parsed["id"],
    player_cards=owned_native_cards, player_wall_hp=100000,
    player_strategy=None, max_turns=80,
    input_source={"kind": "explicit_offline_inputs"})
result = battle.run(max_steps=10000)
```

以上 HP／回合只是明示人工輸入的例子。mode 的 maxTurn、玩家狀態、載入配置範圍及 response 與哪個 request／關卡相對應，都須有外部來源；不從 XML baseHP、descriptor 或 side 名稱補值。截斷、尾巴、錯 command、錯 result、未知 import、未通過完整回查或超預算均阻擋。

這解決了「外部完整 body 已提供時，client 如何真的取得並使用最終敵卡」；仍未解決「伺服器如何由972個 descriptor 及隨機／版本狀態產生這個 body」。不能藉由人工 body fixture 把所有關卡升為實服 Verified，也沒有實作積分、獎勵或帳號持有。此批沒有帳號、網路、AVD、卡牌、銘文或資源操作。

詳細位址、雜湊、原包／快取分開的完整終局與配置 checkpoint 重建重播，原批保存在 `evidence/native-response-producer-0433-20261031.json`。獨立審核發現原版可接受 NaN 後，新增的有限值邊界、六種外部 body 負例、有限極值案例與新程式重跑收據另存 `evidence/native-response-finite-0433-20261031.json`；原20例與原程式雜湊保留，沒有改標為修訂版執行。


## 一般request的來源身分綁定（2026-10-31）

新增[一般關卡context綁定](ordinary-context.md)：以真正開戰的Story ID與Difficulty零基索引，嚴格對回兩份配置各552個既有encounter來源及原XML片段。10項純測試與1104個來源身分回查通過；這只閉合來源身分，XML到最終敵Card、rune、初始化抽樣及server response關聯仍未知，972個legacy關卡未因此解除阻擋。完整[來源與正式API收據](../evidence/native-ordinary-context-0433-20261031.json)與[整合審核](../evidence/full-model-ordinary-context-integration-20261031.json)分開保存；沒有新增原生對局、實讀或配隊結論。
