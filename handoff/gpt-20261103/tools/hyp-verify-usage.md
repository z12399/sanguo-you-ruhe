# 明示養成假設的完整冷配置重播

`hyp_verify.py` 是獨立的條件驗證通路，支援持有基因的 `@星級`、`~60/70/80`、`+可取得銘文`，可組合。`newXX` 明確拒絕。它不修改持有來源、正式 `guild_boss` 模組或其凍結 binding，也不接受原正式 runner 的 permit。

此工具在 2026-11-03 完成 13 項純資料／測試替身檢查及獨立來源審查，之後完成董白 B 不變更控制組與 D 法正五星假設，各一組真正 main／完整 cold CP。[實際結果獨審](../../../evidence/hyp-verify-native-review-20261103.json)保存完整來源與原件核對；兩組各自 CP 相同，B 與正常通路全部戰鬥 view 相同，但 observer 原始位址與兩個 raw byte 欄有差異，不能宣稱跨通路完整 raw 相等。

## 使用

從專案根目錄執行。以下先以法正五星＋紅魔粽八卡隊示範；所有銘文仍用現有配置。

```powershell
$py = 'E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe'
$env:SANGUO_NATIVE_LIBRARY = 'E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
& $py -X utf8 handoff/gpt-20261103/tools/hyp_verify.py 1100 outputs/1100-D-fullcp-new card68 card161@5 card164 card124 card152 card67 card81 card184 --seed 5000 --check-only
```

`--check-only` 不建立輸出、不讀 ELF、不啟動 VM 或 worker；它會列出每卡觀測前值、假設後值、欄位差異、推導成本及建構器來源比較。原生銘文衝突 getter 留在每次真正執行前，純檢查不宣稱完成它。

通過審閱後，可把最後的 `--check-only` 改成 `--run`，在新的輸出目錄執行一次 main 與一次完整 cold CP。每個呼叫只有一個 worker；全專案同時執行的數量由 root 控制，不因工具只有一個 worker 就忽略總 CPU／六 worker 限制。

也可先用 `--prepare-only` 固定 `request.json`、`plan.json`、`authorization.json` 與 `preregistration.json`。審查後用下列入口執行原計畫，不重新組裝或覆寫：

```powershell
& $py -X utf8 handoff/gpt-20261103/tools/hyp_verify.py run-plan outputs/1100-D-fullcp-new/plan.json outputs/1100-D-fullcp-new/authorization.json outputs/1100-D-fullcp-new/native
```

`--scenario` 可指定已有合法 Boss 情境；仍要經原純 composer 及來源 pin 檢查，Boss ID 必須相符。若未指定，沿用 `hyp.py` 的情境選擇。種子 0 保留情境原亂數帶，其餘種子使用與快通道相同的固定產生法。

## 輸入與來源分層

1. 先由原 `io.compose_file()` 驗證未修改的基準情境；另外從未修改持有 Card14 組成所選牌序基準。
2. 重用 `hyp.preflight()` 檢查禁卡、使用者星級限制、可取得銘文、等級／進階門檻、CardID 重複與成本。沒有啟動 `Search` constructor 或 multiprocessing。
3. 假設轉換只允許星級、銘文、等級與其必要的 evolve／攻血派生；等級面板依固定 CardBaseInfo 計算。原始持有 Card14 保留於 `observed_before_Card14`，改後值另列 `hypothetical_after_Card14`，不回寫來源檔。
4. 原生輸入在獨立 `effective` 欄；牌序、八張上限、種子與預算在控制欄；舊 attribution 明示僅屬基準。新 request 的 `actual_owned_request=false`，新卡取得、實服合法性與積分均未驗證。
5. 每次載入計畫，都從原情境、genes、seed 和預算重建整份 request，逐值相等才通過。刪掉差異底帳、改原王／攻血／tuple／亂數／控制、誤標觀測或漏來源均拒絕。

來源集合包含原 binding 全部 files／external dependencies、binding 自身、此工具與 hyp/search/ladder、任務限制、所有直接資料來源，以及原生 `COMBAT_REQUIRED_TABLES` 與預檢使用的 InscriptionGuide。從原 Python 原碼以 AST 讀取配置表清單，不為純檢查提前 import native。原配置 provider 在真正載入時仍核其 manifest；原庫固定為 19,307,264 bytes、SHA-256 `31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a`。

## 原建構器的沿用範圍

`constructor_derivation` 記錄原 `src/sanguo/_guild_boss/runner.py::build_battle` pin、原與新 `Engine` 起始行、巢狀類 AST 雜湊及相等判定。巢狀 `Engine` 類逐語法節點相同：三個觀測屬性、`_call` 的 gate／原 start callback／observer flush 均保留。

| 區段 | 處理 |
| --- | --- |
| permit、ELF 核對 | 換成新 namespace 的獨立精確 permit；不調用或修改原 permit，也不先用原 permit 開引擎再換 request |
| Engine 類 | AST 與原函式內的類完全相同；相等檢查不通過即拒絕組裝 |
| NativeReplayBattle 建構、Observer、load_combat_config、cold checkpoint | 沿用原順序；只另存新 request 與建構器來源 |
| 實驗 primary HP tap | 本版不支援，維持 `None`；不宣稱完整 gross 認證 |
| 初始化與完整執行 | 直接重用原 `_run_pass`，連同原 `initialize_started_battle`、`prepare_profile`、`step`、原終局檢查 |
| 冷 CP | 回到載完配置、尚未初始化對局的 checkpoint，再完整重跑；每輪都執行銘文衝突檢查 |
| 對比 | 原 `legacy.first_difference` 比完整兩份語義原件，另核兩輪衝突檢查一致；沒有只比較終局傷害 |

額外核對兩輪起始 decoded state 的 maxTurn，避免新 request 種類略過舊函式只針對 rotation 名稱的額外讀回檢查。沿用全部原始記錄及失敗保存，不裁減 raw 或自動重試。

預算固定上限為整體 600 秒、20,000 microsteps、200,000 events、兩個 native 終局；Gate 對 main＋CP 合計計數。ELF 只在獨立 permit 重核後讀取，native import 更晚。所有輸出必須是 `outputs/` 內的新目錄；來源或計畫在執行前後變更都阻止接受。

## 結果與限制

成功結果保存 main／CP 兩份完整壓縮 raw、原始 journal、metrics，以及 `result.public.json`。`--run` 另在計畫目錄寫 `summary.json`；`run-plan` 的結果在指定原生輸出目錄。兩份完整已觀測語義相等，不等於比對所有 guest 記憶體位元組，也不等於實服校準。

只報 `primary_known` 王體已知傷害、結束回合與來源；`certified_primary_gross`、server 分數／合法性與取得驗證保持 null。失敗保留已完成 main、可取得的部分 observer／engine 狀態及 failure 記錄，沒有成功摘要或自動重試。

純測入口：

```powershell
& $py -X utf8 -m unittest discover -s tests -p test_handoff_hyp_verify.py -v
```

測試涵蓋來源與所有有效輸入竄改拒絕、三種基因組裝與快通道一致、實際持有來源未變、獨立 permit 與原 permit 互不接受、整份 main／CP 原件保存及 CP 失敗不產生成功結果。執行流程測試使用明示測試替身，不建立 VM；真正 native 的 B／D 驗證另列於上方收據，不計入這 13 項純測。


後續[原始byte欄位邊界查核](../../../docs/native-observer-raw-fields-20261103.md)已將B控制中六類的兩欄差異定位到技能配置物件之外。使用結果時不得把這兩欄當該六類旗標；舊raw與工具來源不改，其他類型需各自核對。
