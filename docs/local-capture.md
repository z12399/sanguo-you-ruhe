# 本地 ADB 原始證據採集

此工具使用 Python 3.12 標準函式庫，從已啟動、已授權 ADB 的 Android 裝置擷取畫面與短錄影。模擬器或手機皆可；它不啟動模擬器、不更新或安裝遊戲、不登入、不點擊遊戲，也不 root 或繞過擷取限制。

輸出是原始媒體與旁邊的 manifest，尚未成為正式來源、欄位斷言或實戰觀測。套件版本、畫面內容與伺服器實際結算配置必須分別確認。截圖只能證明畫面所顯示內容，不能直接驗證技能實際效果。

## PowerShell 使用方式

在倉庫根目錄執行，先設定模組路徑。下列套件名及裝置連線位置均為範例，必須換成現場確認的值；不要依遊戲中文名稱猜測渠道。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$taskAdb = 'C:\Users\DefaultUser\AppData\Local\Android\Sdk\platform-tools\adb.exe'
python -m sanguo.capture --help
python -m sanguo.capture --adb $taskAdb probe
```

`probe` 預設只輸出裝置 serial 的雜湊與連線狀態。需要取得本機指令參數時，可明確要求顯示 serial；此輸出不要提交 Git 或放到公開紀錄。

```powershell
python -m sanguo.capture --adb $taskAdb probe --show-serial
$taskSerial = '127.0.0.1:5555'
$taskPackage = 'org.longs.cardgame.google'
python -m sanguo.capture --adb $taskAdb probe --serial $taskSerial --package $taskPackage
```

指定套件的 `probe` 查詢 Android release／SDK、`wm size` 的實體與覆寫尺寸、套件 versionName／versionCode。無法讀取套件版本時停止，不用推測值繼續。它不輸出完整 `dumpsys`，也不查詢帳號、聯絡人、Cookie、Android ID 或裝置硬體序號。

人工將遊戲切到預定畫面、確認沒有帳號識別資訊後，擷取一張 PNG：

```powershell
python -m sanguo.capture --adb $taskAdb screenshot --serial $taskSerial --package $taskPackage --output 'outputs\raw\jushou-skills-top-001.png' --channel 'google_play' --mode 'collection'
```

工具從 `adb exec-out screencap -p` 接收原始 bytes，不經過 PowerShell 5.1 的文字重新編碼。寫入前檢查 PNG 簽名、IHDR 尺寸、chunk 完整性與 CRC、IEND。這是容器完整性檢查；仍需開圖確認可讀、內容正確、技能未截斷，且不代表已完成像素解碼或機制驗證。

錄影預設 15 秒，可指定 1 至 180 秒：

```powershell
python -m sanguo.capture --adb $taskAdb record --serial $taskSerial --package $taskPackage --output 'outputs\raw\battle-001.mp4' --seconds 15 --channel 'google_play' --server '已確認的伺服器代號' --mode 'dungeon'
```

錄影使用 Android `screenrecord --time-limit`，完成後 `adb pull`。成功保存後只刪除此輪隨機命名的裝置暫存檔；失敗不自動重試，若有裝置部分錄影則保留，錯誤訊息提供該暫存路徑。部分裝置不支援 `screenrecord` 或禁止畫面擷取時，工具停止；不自動換通道繞過。此方式通常不含聲音。MP4 僅檢查 `ftyp` 標頭，必須另外播放或完整解碼檢查實際時長、黑畫面、截斷及戰鬥結果是否完整。

## 輸出與審核

每份媒體旁會有 `<原檔名>.manifest.json`，UTF-8 無 BOM，包含：

- 媒體檔名、大小、SHA-256、隨機 capture ID。
- 開始與取得時間，固定標明 `Asia/Taipei`、UTC+08:00。
- 裝置 serial 雜湊、Android 版本、畫面尺寸、指定套件與套件版本。
- 渠道、伺服器、模式；未提供即為 null，伺服器規則版本保持未知。
- `raw_unreviewed` 與尚未完成的個資、畫面、解碼、機制審核旗標。

工具不檢查指定套件是否為當前前景，manifest 明示 `foreground_package_verified=false`。使用者必須在採集時人工確認；即使套件已安裝，也可能拍到啟動器、登入頁或其他應用程式。畫面可能包含個資，原始媒體保留在本機，提交前另行檢查與製作遮蔽副本，不覆寫原始證據。

輸出路徑若已有媒體或 manifest，一律停止，不提供覆寫選項。錄影已取回但本機建立目錄或寫入媒體失敗時，裝置原始錄影保持不刪，錯誤訊息提供其 `/sdcard/sgyr-capture-...mp4` 復原位置；若本機已產生部分檔案也會保留並明說，不自動清除或覆寫。可另以明確指定裝置的 `adb pull` 取回至新檔名，再重新驗證。若媒體成功但 manifest 寫入失敗，媒體仍保留並回傳錯誤，不重新取樣。錯誤 exit code 為 2；成功為 0。請使用新的流水號檔名，將失敗與成功批次分開記錄。

`outputs/` 已被 Git 忽略，適合本機原始媒體；GitHub 只保存工具、可審核的索引與整理後資料。原始證據需另行備份；留在 `outputs/` 不代表已保存至 GitHub。檢查完成後，依 `templates/` 建立正式 source、entity、claim 或 observation，附上來源定位、日期、渠道／版本／伺服器／模式，再執行既有 `python -m sanguo validate`。此工具不會自動改動 `data/`。

第一輪以一名武將完整技能頁、地牢完整規則頁和一段含配置及結果的簡單戰鬥為目標。需要捲動的技能頁保留重疊區；未看清的字與數值繼續保留未知。先確認採集流程可重複，再擴大圖鑑或戰鬥樣本。
