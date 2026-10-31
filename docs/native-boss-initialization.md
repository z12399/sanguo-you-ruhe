# 魔王／模式初始化的原生輸入邊界

適用：Google 國際版 APK 0.43.3／102 的凍結 AArch64 程式。原包配置與 2026-10-31 更新快取候選分開驗證；快取優先順序、伺服器等價與帳號實戰校準仍未知。

`src/sanguo/native_boss.py` 新增 `NativeBossBattle`，繼承既有原生後端。它把明示欄位交給真正的 `BattleLogic::initPlayers`，沒有覆寫原生戰鬥函數，也沒有改動已凍結的 `native_battle.py`／`native_oracle.py`。一般卡牌、八表依賴、兵法、額外卡與特殊條件仍經原生執行。

## 已確認的三條入口

| 入口 | 收到的 response 欄位 | 傳入 initPlayers 的三個 int |
| --- | --- | --- |
| 魔王 `onWebBossStart`，`0x7c0cbc` | `+0x14`、`+0x18` | `(+0x14, +0x18, +0x18)` |
| 軍團邪神 `onWebGuildBossStart`，`0x7c1d14` | `+0x14`、`+0x27c`、`+0x280` | 原序傳入三值 |
| 軍團副本 `onWebGuildInstanceStart`，`0x7c8a18` | `+0x14`、`+0x18`、`+0x1c` | 原序傳入三值 |

這些欄位在各 `MessageReturn…Start::parse` 中由 `SocketPackageIn` 讀取；不是此三條入口把 XML `baseHP` 直接抄進來。離線 adapter 要求 caller 明示欄位及來源，不會用 `baseHP`、面板當下值或預設值補缺。

三個 int 的已確認運行意義：

1. 第一值是敵方原始 primary vector 的零起始卡位。建構子從前往後遍歷，每張後減一；不是反轉牌序。
2. 第二值先存至 `BattleLogic+0x2c`，由 `getBossHp()` 讀取；其非負判斷還決定是否覆寫選中卡牌。
3. 第三值存至 `BattleLogic+0x30`，並在第二值非負且卡位匹配時寫入選中 `BattleCard+0x84`、`+0x88`。

初始化後的 `checkBossHp()` 會把 `+0x2c` 更新為有 boss flag 之敵卡的 `max(currentHP,0)`。不同 producer 的第二、第三值可以不同，不能按熟悉名稱自行合併。

## 更正先前的 HP 欄位誤標

舊 `evidence/encounter-producers-0433-20261031.json` 的 `native:boss_override_tuple` 將 `+0x84/+0x88` 寫成 current/maxHP，這部分錯誤。該凍結檔保留，由新證據明示更正：

| getter | 位址 | 欄位 |
| --- | --- | --- |
| `getHP()` | `0x9db274` | `+0x84`，currentHP |
| `getHPBase()` | `0x9db27c` | `+0x88`，HPBase |
| `getMaxHP()` | `0x9db284` | `+0x8c`，maxHP |

因此第三值在此初始化階段覆寫 **currentHP 與 HPBase**；**maxHP 保持原卡建構值，AT 也不變**。實際 probe 刻意讓曹植的輸入 HP=7777，得到 currentHP=7777、HPBase=7777、maxHP=1000000000、AT=1300。這是人工輸入的原生分支驗證，不是魔王實服 HP。

第一次 wrapper 把 maxHP 也當作覆寫目標，原生回查即阻擋。失敗輸出保留於本機 `outputs/native-boss-test-attempt-001.txt`；沒有放寬檢查來掩蓋差異，而是重讀 getter 後修正新 adapter。

## 使用方式與回查

```python
from sanguo.native_boss import NativeBossBattle

battle = NativeBossBattle(library, repository, manifest=manifest)
battle.load_combat_config()
# down/up 必須是 battle.create_card(...) 建立的原生 Card 指標。
battle.initialize_battle(down, up,
    boss_initialization={
        "producer": "guild_instance_response",
        "response_fields": {"0x14": 1, "0x18": 9001, "0x1c": 7777},
        "expected_card_id": 592,
        "input_source": {"kind": "synthetic_offline_fixture",
                         "server_response_received": False},
    },
    tape=bytes([1, 100, 50, 10, 90, 25, 75]),
    max_turns=12, wall_hp=(1000000000, 1000000000),
    strategies=(None, None))
result = battle.run(max_steps=5000)
```

上述數字只是刻意區分欄位的人工測試條件，沒有推定玩家持有、養成合法性或實服數值。`expected_card_id` 防止欄位選到另一張卡；卡位、數值範圍、source 與 producer 欄位集合都嚴格檢查。魔王 response 的兩後值必須來自同一 `+0x18`，不可自行填成兩個不同值。

原生 `initPlayers` 執行後及 `start` 前各回查一次：logic tuple、模式 flag、選中實例的 boss flag、currentHP、HPBase、maxHP、AT，以及其餘 primary 卡未被該 tuple 改動。任何不符即停止；明示輸入、各階段回查與原生輸出分開保留。負的第二值會保留原生「不覆寫卡牌」分支，亦有獨立測試。

## 仍未閉合的 20 筆配置

原包／快取候選各有 12 筆魔王、2 筆軍團邪神、6 筆軍團副本配置。`mode_encounter_requirements()` 逐筆列出所需 response offsets，`automatic_tuple` 保持 `null`。已接通的是**給定明示 response 欄位後的原生初始化**，不是宣稱這 20 筆配置能自行重建當前伺服器對局。

正值配置 `limitTurn` 在魔王與軍團副本開戰路徑乘二，再傳原生 setter。軍團邪神路徑使用 `BossShowInfoManager.getBossShowInfo`；其選中哪筆 `SpecialBoss` 配置仍是外部狀態，不能因兩張表恰好都填40就混用。沒有推定 `effectParam` 的附加技能、積分、獎勵或伺服器結算。

函數雜湊、失敗保留、原包／候選分開的完整原生終局及 checkpoint 重播收據見 `evidence/native-boss-initialization-0433-20261031.json`。10 項測試含 4 項真正原生整合；有限人工案例不代表所有魔王、配置分支或實服都已驗收。
