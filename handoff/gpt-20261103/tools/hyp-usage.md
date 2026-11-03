# 成對驗證工具補強（2026-11-03）

`hyp.py` 保留任務包的三個位置參數；JSON 第一項固定為基準。任何一隊預檢失敗就整批拒絕，不會跳過首隊並偷偷換基準。這是離線假設比較，沒有帳號操作。

在專案根目錄的 PowerShell 使用：

```powershell
$env:PYTHONPATH='src'
$env:PYTHONIOENCODING='utf-8'
$env:SANGUO_NATIVE_LIBRARY='E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
$env:HYP_N='8'
$env:HYP_START='3000'
$env:HYP_PROCESSES='4'
& 'E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe' handoff/gpt-20261103/tools/hyp.py 1001 outputs/new-unique-run spec.json --check-only
# 移除 --check-only 才會執行原生。輸出目錄須未存在。
```

`HYP_PROCESSES` 預設 4，只接受 1–6。此限制是單次程序的上限；多代理共用的總 worker 數及 CPU 約 40% 仍須由主代理統一控制。`HYP_N` 至少 2；從多隊挑出的首選須另用未參與挑選的新種子複驗。

預檢由所選凍結 XML 讀取 `AbandonCard`／`AbandonForce`。1002／1012 拒絕 CardID 36、65、72；加成 CardID 155、181 另列，互不混用。GuildBoss 表沿 runtime manifest 的原包 fallback 位置讀取。預檢也檢查重複卡種、成本、最多 8 張、銘文裝備階級及使用者提供的星級／等級／取得限制。這些是現有工具可檢查的範圍，不等同於實服合法性認證；銘文原生衝突仍可能在執行時拒絕。

`new<ID>` 解析可取得範圍內的假設副本，預設 Lv70、最多 5 星；可套用 `@星級`、`~等級`、`+銘文`。已有同卡不妨礙建立假設副本，但同隊重複 CardID 仍拒絕。輸出逐槽記錄實際採用的星級、等級、銘文及現有符文，不只回報未套用修飾的原持有面板。

每次執行新增 `summary.json`，包含種子、來源雜湊、完整牌序、逐種子傷害與終局回合、失敗、均值及分位數、相對固定基準的成對差。`win_rate` 是本批候選傷害高於基準的比例，不是遊戲勝率。失敗場次不算零傷害；任一側不完整時，該成對比較及估分為 `null`，程序回傳碼為 2。已完成部分的描述統計仍保留，不能拿它替代完整樣本結果。

週一／週二估分從 XML 讀取 `SpecialCard`、`SpecialForce` 與 `effectParam`，沿用軍團加成 0.35 的加算假設，明標「待驗證假設」。其餘目標只報王傷害，`score_estimate=null`。`SpecialSex` 原值保留為 metadata，尚未提供其估分 consumer。所有估分均不是伺服器積分。

成對半寬沿用 `1.96 × 標準誤` 常態近似，沒有校正小樣本與多重比較；不再自動標記為「real」。此捷徑只跑 main，選定方案仍須正常 main＋完整 coldCP。原始 `results.jsonl` 保留在本機輸出；要交付的結論與小型證據另存 `docs/`、`evidence/`。

純資料回歸：

```powershell
& 'E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe' -m unittest discover -s tests -p test_handoff_hyp.py -v
```

此測試不啟動原生、Pool 或遊戲；原生相容性須由主代理以小批實際執行另驗。
