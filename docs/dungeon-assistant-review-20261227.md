# 探地牢助手的 BAT 能不能用

**這台電腦可以開，建議拿來輔助手打。** 目前最需要修的是換牌後清掉舊答案，接著要讓勝率和長期規劃反映沒測到的敵陣。這一版可以查本關陣容，但「再找 60 秒」未必增加獨立樣本，右側的預計關數也不宜用來決定要花多少資源。

2026-12-27 台北時間核對 [Claude 分支 bdd23d1](https://github.com/z12399/sanguo-you-ruhe/tree/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon)。當時的 `main` 為 `06c923f`，沒有這個助手。整個資料夾要留在原專案裡，單獨複製 BAT 無法使用。本文是程式審查，沒有修改助手、操作遊戲或新增戰鬥。

## 開始手打之前

- 到上述分支的 `tools/dungeon` 雙擊 `探地牢助手.bat`，保留黑色視窗。預設網址為 [本機助手](http://127.0.0.1:8777)。啟動時看手機連線提示，計算需要手機。
- 正式助手讀 `outputs/phone-native/dungeon/page.json`。檢查時這個檔案尚不存在，會從開局 20 選 8 開始。另一支推關程式的 `rog/run.json` 和測試用的 `dungeon-test/page.json` 都不會自動接入。中途接手要先核對關數、持牌、銘文和剩餘次數。
- 暫時避免在已排好隊後直接刪換隊員。需要更正時，先用「上一步」退回選敵陣之前，再重新排隊。若要刪的是上一場隊員，先確認上一場紀錄也正確。重置與刷新只按一次，等畫面更新。`UNDO` 在記憶體，重開後無法撤回上次操作。

## 已驗證的範圍

| 項目 | 確認結果 |
|---|---|
| BAT 與網站 | Windows、Python 3.12.4、NumPy 2.2.4。直接呼叫原 BAT 兩次，各約 2.1 秒取得第一份狀態。首頁、JS、CSS、卡表、敵陣可讀。點選 20 張的資料重開後仍在，手動拿 8 張可進入選敵陣，再撤回。測試用臨時資料夾和獨立連接埠，關閉自動開瀏覽器，隔離 ADB。未檢查瀏覽器外觀。|
| 手機 | 另透過既有 ADB 唯讀查到指定手機已連線。執行檔有執行權限、共用函式庫可讀，執行檔、啟動資料及 8 個 XML 與電腦部署來源的 SHA-256 一致。未執行手機戰鬥。|
| 舊紀錄核對 | 用另一支推關程式第 1～333 關固定截點，按時間還原持牌。開局 20 張、66 次選卡、266 次選銘文、335 次出戰均通過對應檢查，包含候選範圍、張數、出戰隊伍與持牌、敵陣編號、銘文衝突、統率與單一兵法。兩次重打都有計入。這驗證資料相容，沒有驗證助手會做出相同的選擇。|
| 既有助手測試 | 另查到測試存檔停在第 31 關選卡，記有 30 場。依[原作者測試說明][plan]，這批用手機估勝率，再依勝率抽勝敗。351 關的另一批只驗流程。兩者都不能當成遊戲實戰。|

## 先修會給錯答案的地方

### 1．手動修改持牌後，舊隊和舊建議仍然有效

**已重現。** 用第 333 關的牌與出戰陣容建立隔離副本，在同關移除出戰的于吉。網頁後端仍回傳含于吉的舊隊，也接受「打贏了」。到第 334 關準備算銘文時，讀取上一隊的于吉就出現 `KeyError`，還沒進入搜尋。另一個測試讓選項在計算中變動，舊結果仍可寫回新選項。

[修改持牌、記錄結果][edit]只在有傳關數時才清掉舊隊。[計算完成時][job]只比關數和階段。[銘文統率檢查][ins]假定上場卡都在現有持牌內。

**修正與驗收。** 持牌、銘文、候選或敵陣一變就讓舊結果失效。結算前重新檢查出戰名單，計算完成時核對輸入版本。刪掉一名隊員後，舊隊不能再被提交，下一步要能正常重新選隊。

### 2．同一批結果可以重複計入勝率

**已重現。** 取助手測試隊庫一筆 698 勝／700 場，用相同請求把這份既有結果送入空隊庫兩次。第二次變成 1,396 勝／1,400 場。比例相同，但[隊庫排序][rank]會隨場數增加而減少扣分。這是重放舊資料的核對，實際有多少隊已被重複計數未知。

[排隊複驗][lineup]使用固定的種子編號 73，[執行器][seed]同一敵陣和版本會組出相同起始值。[隊庫][rate]只在單次呼叫內去重。多次複驗、平行搜尋和背景搜尋都要防重。另查到[陳到（編號 205）][seen]手動指定隨機格後，改關數時畫面已清空，程式內仍保留已見卡。隊庫也沒有區分「已看見對手」和「未看見對手」。

**修正與驗收。** 同一輪比較不同隊伍可以共用亂數。同一隊重打要記錄敵陣版本、已知格、種子範圍和設定版本，重複送入同一批後仍應只有 700 場。將本關可見卡與後續規劃隔離。

### 3．增加戰鬥場次也補不到未抽中的對手

**已確認設定。** [敵陣產生程式][variants]對未揭露的卡片和銘文固定抽最多 8 組，抽到重複的版本會更少。用[設定列舉程式](../evidence/cross-mode-20261227/check.py)對照，301 關起的 39 組敵陣中，23 組沒有涵蓋所有可能版本。第 301～333 關的 34 筆舊出戰紀錄，24 筆遇到這 23 組之一。這不代表遇見的實際版本一定漏測。

| 敵陣編號 | 設定可組出 | 助手固定樣本中的不同版本 |
|---|---:|---:|
| 306 童淵、315 董白，各自 | 64 | 8 |
| 303 呂布 | 16 | 6 |
| 320 辛憲英 | 4 | 3 |

**建議。** 少量版本按設定權重全部算，多版本在最後複驗時換一批敵陣版本，並顯示涵蓋數。8／64 是組合涵蓋度，不能換算成勝率誤差。實服抽樣權重仍待驗證。

### 4．後續規劃把缺資料的敵陣略過，卻可能顯示「夠用」

**已重現邊界條件。** 用人工指定的查表值測[規劃函式][route]，沒有打任何戰鬥。第 301 關 39 組敵陣，若已知的都填 100%，僅有 23 組時不畫預測，改成 24 組便畫到第 360 關，預計消耗為 0。另 15 組完全沒資料。[介面][display]仍能顯示剩餘次數夠用。這是刻意測試缺資料情境，並非玩家預測。

[消耗公式][spend]把刷新代價估成 1.2 次，另加低勝率權重，做選項排序有用途。規劃又把重置和刷新相加，無法分辨其中一種已用盡的情況。另以重置 0、刷新 2、勝率 80% 核對[敗後提示][reset]，文字仍建議重置，重置按鈕卻已停用。

**建議。** 先顯示涵蓋率、缺哪些敵陣與已知部分的估值。重置和刷新分開算，無資料時避免保證夠用。按鈕和文字共用同一判斷。這比把每隊複驗場數加倍更優先。

## 接下來的工程順序

1. 先處理狀態一致性。除了改牌以外，連續送出兩次重置也能讓餘額從 10 扣到 8。後端應檢查當下階段和同一次操作是否已處理。
2. 修正重複計數及未知敵陣的處理，再評估後段選牌。301 關新增的關平、曹植、黃舞蝶、魔孟獲都能選，但[後段常用程度][late]表沒有這四張，全部取預設 0.1。第 301～333 關的 7 次選卡有 4 次出現其中至少一張。0.1 只影響部分排序，並非整張卡的勝率。原作者也記錄了百關後的全局銘文配置尚未整合。
3. 補啟動與存檔保護。把工作目錄改成不存在的新路徑，已重現 [libd.py][libd] 建立子資料夾時直接退出。這台電腦已有該目錄。啟動前應先建立父目錄，檢查 Python、NumPy、XML、ADB 和手機檔案。[讀取存檔][load]失敗時應保留原件並顯示原因，避免將損壞的進度當成全新一輪。

## 核對範圍與來源

Google Android 國際版 0.43.3，沿用 2026-12-25 實機設定與專案 ExpConfig，伺服器小版本未知。2026-12-27 讀取本機 `outputs/phone-native/rog/run.json` 到第 333 關為止、`dungeon-test/page.json` 和 `dungeon-test/know.json`。只引用統計與重現步驟，未提交原始裝置資料。程式連結固定在審查當時的提交。

[plan]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/docs/dungeon-offline-program.md#L8-L13
[edit]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/server.py#L106-L130
[job]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/server.py#L45-L76
[ins]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/picks.py#L56-L61
[rank]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/know.py#L136-L146
[lineup]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/picks.py#L157-L187
[seed]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/rogsim.py#L284-L295
[rate]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/know.py#L116-L126
[variants]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/rogsim.py#L137-L172
[route]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/picks.py#L211-L237
[display]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/web/app.js#L187-L193
[spend]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/draft.py#L14-L20
[reset]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/web/app.js#L159-L169
[late]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/picks.py#L8-L15
[libd]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/libd.py#L4-L7
[load]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/server.py#L11-L16
[seen]: https://github.com/z12399/sanguo-you-ruhe/blob/bdd23d1f0eb5e5ed4f94dcdda0927a1eac0f028a/tools/dungeon/engine/rogsim.py#L137-L149
