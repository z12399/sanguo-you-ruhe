# 手機原生戰鬥執行器（sgrun）

在 Samsung A52s（arm64，Android 14）上直接執行遊戲戰鬥程式 `libMyGame.so`，
結果與電腦上的 Unicorn 模擬器（`src/sanguo/native_*.py`、`_guild_boss/search.py` 的 Worker）逐場相同。

- 電腦 Python：每場約 5～11 秒（另需約 45 秒冷啟動）。
- 手機 sgrun：冷啟動約 0.17 秒；每場中位數 2.0 毫秒（p90 6.9 毫秒）；6 程序約 560～760 場/秒，8 程序約 960 場/秒。

## 檔案

| 檔案 | 用途 |
|---|---|
| `sgrun.c` | 手機端執行器：自寫 ELF 載入器、libc 邊界、冷啟動、每場 fork 執行 |
| `export_cases.py` | 電腦端匯出器：用現有 `search.compose_case` 產生每場完整輸入 |
| `compare.py` | 逐場比對手機結果與 Python（strat.py 格式）參考結果 |
| `build.sh` | 以 NDK 27 編譯，輸出 `outputs/phone-native/sgrun` |
| `run_phone.sh` | adb 推送匯出目錄與 sgrun，執行並取回 `phone-results.jsonl` |
| `dltest.c` | 早期可行性測試（dlopen） |
| `export_smash.py`、`ref_smash.py`、`summarize_smash.py` | 闖天關等一般對戰：匯出（pos=-1）、電腦端原生參考、勝率彙整（見 docs/smash-floor43-20261210.md） |
| `guild_instance.py` | 軍團副本六關：組隊、匯出、手機批次、彙整（見 docs/guild-instance-20261222.md、docs/guild-instance-20261228.md）。持卡預設 12/26 快照，重現 12/22 的數字要設 `SG_ROSTER`；開跑前會等手機電量夠；批次名稱只能用英數字，中文路徑會讓 adb 上傳卡死 |
| `trace_guild.py` | 軍團副本單場逐回合追蹤（電腦端原生引擎，同一份輸入） |

編譯產物、匯出目錄、結果都放在 `outputs/`（已被 .gitignore 排除）。
`libMyGame.so` 只放在手機 `/data/local/tmp/sg/`，不進 Git。

## 用法（Git Bash，專案根目錄）

```sh
export MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8
PY=/e/sanguo-you-ruhe-local/venv-native/Scripts/python.exe

# 1. 編譯（只需一次）
sh tools/phone-native/build.sh

# 2. 匯出：SPEC 與 scripts/wednesday_morning_score/strat.py 相同格式
#    （variants: lineup/sid/lvl/gate/turns，seeds）。情境用 SCEN 環境變數或 SPEC 的 "scenario"，
#    預設週三早場 models/boss-rotation-special1002-scenario-20261102-v2.json。
$PY tools/phone-native/export_cases.py SPEC.json outputs/phone-native/<名稱> --workers 3

# 3. 在手機執行（-j 平行程序數；-n 只跑前 N 場）
sh tools/phone-native/run_phone.sh outputs/phone-native/<名稱> -j 6

# 3b. 彙整：summarize.py 有王終局生命時預設以淨扣排序（並列毛扣）；summarize_net.py 列淨扣細項。
#     淨扣＝王起始生命 − max(終局生命, 0)；起始生命逐場從 cases.tsv 第 6 欄讀（2026-12-08 起），
#     --hp 只作手動覆寫。王被打死的場次照算，不丟掉；沒有結果的場次列在最後。
$PY tools/phone-native/summarize.py outputs/phone-native/<名稱> '對照變體'
$PY tools/phone-native/summarize_net.py outputs/phone-native/<名稱> '對照變體'

# 4.（有參考值時）逐場比對
$PY tools/phone-native/compare.py outputs/phone-native/<名稱> outputs/phone-native/<名稱>/phone-results.jsonl 參考-results.jsonl
```

手機端每場輸出一行 JSON：`primary_known`、`ui_round`（與 strat.py 同義）、`steps`（execTurn 次數）、
`final_turn`、`primary_calls`（對王的 receiveDamage 次數）、`lethal_unverified`、`primary_hp_end`（王終局生命）、`primary_hp_min`（王受傷後最低生命）、`logic`/`cursor`（堆積位址，
可與 Python 對照）、`address_mirrored`、`ms`（單場耗時）。有 `error` 欄位的場次沒有結果。

匯出目錄內容：`boot.txt`（冷啟動原生呼叫序列）、`cases.tsv`（每場一行）、`meta.jsonl`（index 對應變體/種子/兵法）、
`config/*.xml`（依清單 sha256 驗證後複製的 8 張表）。

## 做法

1. **自寫 ELF 載入器**（不用 dlopen）：把程式庫映射到 0x10000000、堆積到 0x20000000，與 `NativeOracle` 相同；
   不執行 `.init_array` 建構子（Unicorn 端也不執行）；驗證程式庫 sha256 與 `LIBRARY_SHA256` 相同。
2. **匯入符號**綁定到 sgrun 內與 Python stub 同語意的實作：遞增配置器（16 位元組對齊、不重複使用、釋放檢查）、
   `realloc`、`memcpy`（=memmove）、`strcmp`/`strncmp`/`memcmp`（回傳位元組差）、`strtod`/`strtol`/`sscanf`
   （同樣的拒絕條件）、`isspace`/`isalpha`、`__errno`（堆積第一格，與 Python 相同位置）、`__strlen_chk`、
   `__vsnprintf_chk`（只接受 tinyxml 錯誤格式）、`__cxa_atexit`。其他匯入全部綁到不可存取的位址，
   一旦呼叫就以名稱報錯（與 Unicorn 端 fail closed 一致）。
3. **程式庫內函式的替換**經 GOT（所有呼叫都走 PLT，已用反組譯確認沒有直接分支）：
   `__cxa_guard_acquire/release`（單執行緒語意）、`CCFileUtils::sharedFileUtils`（回傳注入的 FileUtils，
   vtable+0x20 只提供 8 張 XML 與本場 Replay JSON）、`BattleCard::receiveDamage`（計分包裝）。
4. **冷啟動**依 `load_combat_config` 的順序逐一呼叫原生載入器與全部驗證 getter（含 CardPool 向量、銘文衝突檢查），
   主機端配置（cpp_string、檔案內容）也依相同順序與大小；冷啟動後堆積游標 0x20ce8500。
5. **每場**照 `parse_replay_json` → `initialize_started_battle` → `Worker.run` 的原生呼叫順序：
   RapidJSON 解析同一份 Replay JSON 位元組、BattleReplay 解析、逐卡 makeInfo 與讀回 getter、
   C1 → initPlayers（魔王 tuple）→ setMaxTurn → initPlayerInfos → setCardBattleRandInfo → 讀回 getter → start →
   execTurn 迴圈直到 isBattleEnd。每場在 fork 出的子程序中執行，等同 Python 的 `restore(cold_checkpoint)`。
   實測每場的 `logic` 位址與結束時堆積游標都與 Python 相同。
6. **王的傷害（primary_known）**：`metrics.measure` 以每次 receiveDamage(王) 的「自身 HP 寫入」計算候選值。
   反組譯 `receiveDamage`（0x9dd05c）可知：
   - `[card+0xa4]>0` 或傷害 <0：不寫 HP，候選 0；
   - 否則在 0x9dd0b8 寫入 `new = old - dmg`；若 `new > 0` 立即返回，載入與寫入之間沒有任何呼叫或其他寫入，
     所以候選 = `max(0, max(old,0) - max(new,0))`，與逐次寫入的統計相同（不是回合後輪詢）。
   - `new <= 0`（致死路徑）會經過被動技觸發、可能有交錯寫入，本執行器不處理：計入 `lethal_unverified`，
     `compare.py` 視為不符。
   - 王被釋放後（Python 端視為 allocation_freed）不再計分，與 Python 相同。

## 已驗證範圍（2026-12-03，使用者提供的 A52s）

全部逐場 `primary_known` 與 `ui_round` 完全相同，0 場不符：

| 參考檔 | 情境 | 場數 |
|---|---|---|
| `evidence/wed-am-tianfeng-20261202/v32-results.jsonl` | special1002（週三早場）| 64 |
| 同目錄 `b1`、`b2`、`b3`、`floor64` | special1002 | 64＋40＋24＋128 |
| `evidence/1011-jinghua-20261201/t1-results.jsonl`（gate 0/7/8/9）| special1011 | 16 |
| `evidence/pangde-tue-20261202/run-pm-results.jsonl`（gate 8）| special1011 | 24 |
| `evidence/pangde-tue-20261202/run-am-results.jsonl`（預設兵法）| special1001 | 40 |
| `evidence/thursday-yuji-haoqi-20261104/t2`、`t3` | special1003、1013 | 96＋64 |
| `evidence/wednesday-evening-1012-20261104/e2-results.jsonl` | special1012 | 128 |
| `evidence/saturday-food-20261107/1005-*-results.jsonl` | special1005 | 96 |
| `outputs/1101-level-validation-20261103-run001/results.jsonl`（原七卡，2026-12-06 比對）| 邪張遼 1101 條件情境 | 32 |

另以 Python 重新跑 6 個沒有參考值的種子（週三早場兩隊，20001/20123/20456/20500/20777/20999），
`primary_known`、`ui_round`、`steps`、`primary_calls`、`logic`、結束堆積游標全部相同。
同一批 2000 場以不同平行數重跑，輸出逐位元相同。

## 一般對戰模式（2026-12-10）

`cases.tsv` 的 pos 為 -1 時，sgrun 走一般對戰路線（鏡像 `NativeReplayBattle.initialize_from_replay` 不帶魔王 tuple：initPlayers(-1,-1,-1)、兩方城牆、setMaxTurn、亂數、SpecialInfo、兵法、start 前 initPlayerInfos），每場輸出 `mode:"normal"`、`down_win`、`time_over`、`ui_round`、`steps`、`wall_down`、`wall_up`。2026-12-10 以 27 場（7 組闖天關敵陣、敵卡 Lv70／80、敵城牆 3000／34000）與 `ref_smash.py` 逐場相同。

## 未驗證／不支援

- 王 HP 降到 0 以下的致死路徑（`lethal_unverified>0`）；驗證過的情境王血 10 億，未發生。
- 非空 SpecialInfo（額外卡、勝利條件）：匯出器直接拒絕。
- 支援 `conditional_BossRotation_native_request_v1`（輪替魔王）與 `conditional_Guild_native_request_draft`（軍團邪神條件情境）請求；Guild1101 錄製校準流程不支援。
- Python 端 Gate 的事件數上限（200000）與 600 秒上限不模擬：Python 若因預算中止，手機端仍會給出結果。
  本次驗證的參考檔皆無此類錯誤。
- 沒有輸出 strat.py 的 `strategy_turns` 欄位。
- `search.py` 的 `_case` 在開戰前另做銘文衝突檢查；匯出器比照 strat.py，不做此檢查。
- 只在 A52s 測過。若其他裝置無法使用 0x10000000/0x20000000 固定位址，`address_mirrored` 會是 false，
  此時需重新驗證。
