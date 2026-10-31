# 玩家普通牌組上限：單次唯讀快取

2026-11-01 臺北時間的[公開採集](../evidence/live-player-ui-limits-20261101.json)讀到普通牌組 cost 上限 **166**、解鎖槽數 raw **8**、繼續升階 UI 閾值 **7**。24 reads／21412 bytes，全部12個讀取 region 二讀相等、helper 在 session 前核驗且傳輸已關閉。UTC 採集窗為 2026-10-31 20:45:01.375368 至 20:45:02.199930。

| 值 | 有源含義 | 不代表的範圍 |
| --- | --- | --- |
| 166 | Client+0x58 signed32，普通牌組 cost 上限 | 不是 CardID、金額或元寶，也沒有證明所有裝備 cost 配置與實服等價。 |
| 8 | Client+0x5c signed32，普通牌組解鎖槽數；標準布陣顯示 `min(raw,8)` | 不是戰鬥場上同時存活單位上限，不外推其他模式。 |
| 7 | Common+0x17c signed32，母卡繼續升階選擇 UI 的閾值 | 不是 Role level；不能用它否定所有超此值的既有卡或推導伺服器合法性。 |

[原生來源](../evidence/native-player-ui-limits-source-0433-20261101.json)保留9個完整函式、11個 anchors、4個 typed GOT relocations 與2個 literals。Login 的 RoleBase+0x50/+0x54 經 Role+0x58/+0x5c assignment 到 Client；標準布陣讀這兩欄。Common loader 以 `MaxEvolveTimes@value` 寫入 +0x17c，升階 UI 將 `Card.evolve >= 閾值` 的母卡排除。這是一條來源鏈，未宣稱唯一 writer或本次必來自最新成功登入。

`PlayerCapSnapshot` 只使用 caller 提供的 read callback，固定核4個完整函式指紋／4個 GOT，兩個 guard 只讀1 byte bit0，再讀三個 signed32。全部已消費 region 二讀；short read、錯 code/root/guard、budget 或 torn 都不回 state。沒有 launcher、遊戲函式呼叫、記憶體寫入、重試、UID或姓名讀取。正式[模組](../src/sanguo/live_player_ui_limits.py)相對已採集 observer 只更換 SOURCE locator，[11項純測試](../tests/test_live_player_ui_limits.py)保留原測試算法與假記憶體邊界。

[機器模型](../models/player-ui-limits-observed-20261101.json)分開三個 raw 值與有源 UI 派生。`completed` 僅代表當時所讀初始化快取二讀相等，不是原子快照，也不證明 CommonConfig.Load 成功、有效 manifest、登入 session、持有／裝備庫存、伺服器接受或全模式合法。`player_legal` 保留 null，B 伺服器 producer 與全玩家合法性分子增量均為0。

原 source／callback／tests／採集與失敗時期保留在 outputs 的作者包。正式來源 JSON 與公開採集逐 bytes 保存；採集的 observer SHA 仍指向採集當時原模組，不回標成後來正式 locator 版本。未將私有 callback bytes、動態地址、UID、姓名或私有檔 hash 放入模型。裝備欄位與方向性衝突另見[裝備合法性](native-loadout-legality.md)，不能單憑本次三個上限宣布配隊合法。
