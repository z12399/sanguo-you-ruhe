# Expedition Replay 的 true-stats 路由

日期：2026-10-31。[獨立 adapter](../src/sanguo/native_expedition_replay.py)只接真正 client Replay 的 Expedition 初始化。既有七條 [Replay](native-replay.md)／[response](native-response-producer.md) 與 [Def adapter](native-def-replay.md) 保持各自範圍，沒有放寬 frozen source 或修改原生指令。本批只用離線人工輸入，沒有操作帳號或驗證實服 Expedition。

## 真正的 caller 與來源邊界

`CardBattleLayer::battleReplayStart 0x7c94ac` 讀 `ClientInfoManager+0x163c`，值為 4 且 `+0x15f0` 為 11 時，在 `0x7c9684` 呼叫 `BattleLogic::initPlayersExpedition 0x9d6d84`。兩側使用保存於初始 Replay 的完整 Card vector；後續仍由原始函式消費兩份 BP、RNG、SpecialInfo、非空 down 兵法 command list，再 start。

呼叫者必須明示兩個 raw signed32 selector 與來源；缺值、其他分支或用 mode 名稱代替數字均拒絕。這條 client 路徑使用 BattleLogic constructor 的原生 maxTurn80，入口也只接受 80。

`onWebExpeditionStart` 的 `ExpeditionInfo::processPlayerCard` 屬於原始 response 前處理：會用 carryover Card 對輸入浮點 AT／HP 做限制。Replay 已保存處理後的輸入，這個 adapter 不再做一次。原始 Expedition response、carryover 資料生產及 Extends 仍未接成完整入口。函式 bytes/hash 與直接來源見[布局證據](../evidence/native-expedition-replay-layout-0433-20261031.json)。

## true constructor 與 maxHP 分開

兩次真正的 BattlePlayer constructor 入口均觀測到 `W3=1`。BattleCard constructor 先用原生 getter 建立基礎值與技能，之後才：

| raw Card 來源 | 原生指令與寫入 |
| --- | --- |
| `+0x0c` float32 AT | `0x9daa04 FCVTZS` 向 0 截整，寫 BattleCard `+0x78` current AT component |
| `+0x10` float32 HP | `0x9daa10 FCVTZS` 向 0 截整，寫 `+0x84` current HP |
| exp／evolve | `+0x18 → +0x68`、`+0x30 → +0x74`，原值傳遞 |

ATBase `+0x7c`、HPBase `+0x88`、maxHP `+0x8c` 不因這兩次 true-stats 寫入而變成 raw AT／HP。每張原 Card 另外交真正 false constructor 建立對照；沒有手寫數值公式或把 maxHP 改成來源 HP。

父類 pre-start reader 原本傳入 `use_runtime_stats=False`，該參數是回查標籤。新子類保留父類所有 metadata／BP／Special／command 檢查，另以明示 true reader 回查，並保存父類請求值、實際觀測的 true constructor、raw 儲存欄位與 false 原生對照。它不是只把標籤改成 true：current AT component／HP 必須符合已解析 float32 的截整值，三個 base／max 值必須符合原生對照。

## 從 birth 到第一次抽牌

`drawCardFromDeck 0xa09904` 在 `0xa099b4` 設 `W1=0`，再呼叫 `resetAttribute(false)`。原始 reset 函式在 false 分支跳過把 current AT／HP 回填基礎值，但仍將 maxHP 寫回 HPBase，並清除 AT modifier。

入口分開保存 birth、start 後、第一次 draw 的 reset 前後。唯讀 hook 的後點是 `0xa099d4`，即 reset 返回、hand state1 尚未寫入的位置；完整逐步 snapshots 另保存後續移區與狀態。hook 不寫記憶體、不攔截亂數，也不補 HP。

兩個人工完整對局均通過：第一例 Card220 的 raw `123.5/4567.75` 在三個階段保持 current `123/4567`，原生 ATBase431、HPBase／maxHP3400；第二例的兩側 current 分別為 `899/1234`、`712/2100`，也未在首次 draw 被還原成出生值。第一例刻意使 currentHP 高於 maxHP，以區分兩欄；這是人工原生探查，不證明實服 producer 會接受該養成／戰況。

## 輸入門檻與驗證

完整14欄、evolve／exp、兩個裝備欄、BP／兵法 metadata、SpecialInfo、time、command list 及非空 1–100 初始亂數帶保持原門檻。原生 JSON 沒有表達的 BP `+0x60`、Card `u16+0x3a`、Dialog、RNG position 仍須明示 0，非零或缺失拒絕。BP hash 只覆蓋固定 0x68-byte 本體，Card64B 在 initializer 前另逐 byte 核對，沒有把 BP hash 說成嵌套物件全圖 hash。

true 浮點域限有限 float32，且值落在 `[-2^31, 2^31)`；不模擬 NaN、Inf、超域飽和或未證明的轉換。有限負值只允許人工來源，另作六個 constructor 窄 probe，沒有把它們當已證實的 live 場景或玩家合法性；負值 live 類別明確阻擋。

[6 項測試](../tests/test_native_expedition_replay.py)全部通過。兩場人工局分別 65／68 個 microsteps 跑到凍結 core 的 native end；checkpoint 重播的 snapshots、effect entries、技能名稱、傷害入口、兵法及 first-draw 觀測全等。第二局包含非空 SpecialInfo、ExtraCard 及兵法指令。NaN／Inf、float32 轉換越界、缺 selector／evolve、非零未表達欄及未證負值 live 域均拒絕；錯誤 poison VM，不能讀半初始化成功結果。詳細來源、程式指紋、raw captures 與限制見[執行收據](../evidence/native-expedition-replay-20261031.json)。

這些是指定原生程式與人工輸入的初始化／重播證據。它們不驗玩家持有、模式進度、伺服器接受、積分、獎勵或真 client frame 的所有終止時機，也不把 effect-entry 觀測當成所有技能分支成功覆蓋。
