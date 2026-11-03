# 週三傷口與鎮魂：唯讀狀態追蹤入口

本入口只重播[週三結果](wednesday-result-20261103.md)中兩個已選完整案例：早場 1002 A8412、晚場 1012 C8404。舊紀錄顯示技能提出施加傷口（Wound6）或咒詛（Curse7）的請求，但未保存這兩個狀態槽；新入口直接讀槽中物件與數值，檢查治療、復活、清除的實際時點。這是事後機制診斷，沒有增加獨立種子，也不是新陣容驗證。

適用 Google 國際 Android 0.43.3／102 與固定配置；[原始來源及 PC 對照](../evidence/wednesday-status-sidecar-source-20261103.json)、[預註冊](../evidence/wednesday-status-sidecar-prereg-20261103.json)、[工具](../tools/wednesday_status_trace.py)、[純測](../tests/test_wednesday_status_trace.py)。本頁說明待執行的量測，不宣稱已在指定戰鬥看到這些數值。

## 原程式怎麼讀這兩個狀態

`BattleCard::getAffliction(type)` 讀 `Card+0x108+8×type`；NULL 回 0，否則回物件 `+8` 的 signed32。傷口位於 `+0x138`、咒詛位於 `+0x140`。物件另有 `+0xc` type 及 `+0x18` recipient pointer，能核對槽位歸屬。slot NULL 和 slot 指向已釋放／未識別記憶體不同，後者不讀、不補 0。

- `receiveHeal` 先檢查要求非負、目前 HP 低於上限，再讀傷口值。計算使用原生浮點、轉整數、非負處理及 HP 上限；trace 保留原中間暫存器、施療前後 HP。函數的 raw W0 不當作治療量。
- P202 自身復活先檢查狀態與參數，再讀 owner 的 Curse；大於 0 即在 RNG 前離開。本入口記錄實際 gate 與是否到 RNG 前一條指令；沒抵達 gate 時不歸因給 Curse。
- P53 其他卡復活先選墓地目標，再逐一讀已選 candidate 的 Curse；`>=1` 刪掉這個 candidate，該段沒有重新抽選。只讀實際 gate candidate、已選清單 count 與執行分支，不自行遍歷墓地或再呼選取器。
- Wound／Curse 自身的 virtual `exec` 都回 0。`execNoEffectAffliction` 只有返回 bit0=1 才刪並清槽，因此這個 cleanup 本身不讓兩者遞減或移除。`onLeaveField(true)` 的清理保留 Curse7、false 清全部；`resetAttribute` 兩路都清全部。哪一條路實際發生，以新 trace 為準，不推固定回合數或永久生效。

## 如何執行

```powershell
python tools/wednesday_status_trace.py check 1002-A8412
python tools/wednesday_status_trace.py check 1012-C8404
python tools/wednesday_status_trace.py prepare 1002-A8412 outputs/1002-status-A8412-20261103-run001
python tools/wednesday_status_trace.py prepare 1012-C8404 outputs/1012-status-C8404-20261103-run001
```

`check` 與 `prepare` 都不讀 ELF、不建立 VM。原 rotation 組合器匯入 boss parser 定義，class 載入與執行 native 分開。`prepare` 使用已選場次的原有效 scenario 經原 `service.prepare`／`io.compose_file` 重建全新 inner normal plan、request、authorization；除新的 scenario_file locator 外，整份 request 必須與舊案逐值相同。舊 plan/auth 只作來源，不能再消耗。外層 status plan 另固定原件、工具、預註冊、28 個靜態 hook、動態 LR/SP 返回規則與新 main／CP 兩個終局。只支援上述兩個 normal case。

審核準備結果後，才對指定新 plan 執行，例如：

```powershell
python tools/wednesday_status_trace.py run-plan outputs/1002-status-A8412-20261103-run001/status-plan.json outputs/1002-status-A8412-20261103-run001/status-authorization.json
```

每個 plan 只有一個固定輸出目錄及一個獨佔使用標記；失敗保留原件，不以換輸出目錄重試同一授權。完整原 native raw 留本機，長期來源封裝保存 23 份完整文字原件。若從其他機器接續，須有這兩場原機的完整 raw 與對應固定本機 ELF；缺少原件不允許執行。

## 怎麼判斷量測沒有改變戰鬥

原 `runner.build_battle`、原 `Gate`、原 Observer 與 `_run_pass` 都不改。新 trace 只讀 UC memory/register 和既有 allocation／identity 表，不呼 guest getter、`Observer.identity_for`、`Observer.card` 或 `emit`。在原 journal 已保存完整 projection 後，每個 microstep（含 0）保存所有已有 pointer 的傷口／咒詛欄與原 identity 對應。原 observer 的事件 ID 與 raw 不加入新欄位。主／冷重播各自重設 trace；恢復 checkpoint 時停用觀察。

先存新 main／CP 的原 raw 與完整 sidecar，再比較新 main／CP 和舊 main／CP 四份原件的全部壓縮與解壓 bytes，以及兩份完整 sidecar 的全部 bytes；另核完整原觀測資料與 sidecar 語義。任何差異保留第一處分歧及失敗原件，不產成功 result。`failure-status.raw.json.gz` 保存不可讀範圍、未閉合 frame 等當時資料。通過只代表這兩個有界案例的非干預與重播結果，不代表所有機制、實服輸入、積分或整個 VM 記憶體已驗收。
