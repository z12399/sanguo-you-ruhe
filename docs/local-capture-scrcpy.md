# 本地 scrcpy 無聲長錄影

`python -m sanguo.capture_scrcpy` 是獨立的錄影入口，保留既有 [ADB 採集工具](local-capture.md) 的短錄影與截圖契約。它使用已安裝的 scrcpy，將 Android 顯示串流直接保存到本機；不啟動模擬器、不安裝或更新程式、不登入、不點擊，也不修改 Android `screenrecord` 的 180 秒限制。

scrcpy 的 [v5.0.1 官方錄影文件](https://github.com/Genymobile/scrcpy/blob/v5.0.1/doc/recording.md) 支援無播放、無視窗錄影及 `--time-limit`。本工具固定加上 `--no-control --no-window --no-playback --no-audio`，停用輸入控制、剪貼簿控制、視窗播放及音訊採集。錄影為無聲影片；成功保存仍不代表已錄到完整戰鬥。

## PowerShell 使用方式

Python 3.12 標準函式庫即可執行。scrcpy 與 ADB 必須事先由操作者準備，`--scrcpy` 與 `--adb` 必須指向實際存在的執行檔；工具不下載套件，也不依 PATH 自動選擇另一份 ADB。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$taskScrcpy = 'E:\sanguo-you-ruhe-local\tools\scrcpy-5.0.1\scrcpy-win64-v5.0.1\scrcpy.exe'
$taskAdb = 'C:\Users\DefaultUser\AppData\Local\Android\Sdk\platform-tools\adb.exe'
$taskSerial = 'emulator-5582' # 改成現場確認的研究裝置
python -m sanguo.capture_scrcpy --help
python -m sanguo.capture_scrcpy --scrcpy $taskScrcpy --adb $taskAdb --serial $taskSerial --package 'org.longs.cardgame.google' --output 'outputs\raw\boss-trial-003.mp4' --seconds 600 --channel 'google_package_apkfab_mirror' --server '已確認的伺服器代號' --mode 'boss-trial'
```

`--seconds` 接受 1 至 3600 整數秒，預設 600 秒；這是本工具的資源上限。請求秒數不等於已驗證的媒體時長，外層另給 60 秒啟動／收尾餘量。外層逾時會終止本輪 scrcpy 子程序，不強殺其他裝置或程序，不自動再錄。退出碼為成功 0、採集錯誤 2；輸入參數錯誤由 argparse 回傳 2。

啟動前確認畫面是目標遊戲、沒有要避免拍入的帳號識別，並預留磁碟空間。`--package` 僅用於查詢版本，不會把錄影裁限於該應用程式。應先在關卡或魔王開戰按鈕之前啟動錄影，再確認本輪 sidecar 的 `record.stdout.log`／`record.stderr.log` 出現錄影開始資訊、暫存片段開始增長，才進行遊戲操作；啟動 Python 本身不代表串流已開始。錄影期間不要關閉模擬器或切到含帳密的畫面。需要手動遊戲操作時應使用既有遊戲視窗；此工具不提供控制視窗。

工具只在子程序環境設定 `ADB=<指定 SDK adb 的絕對路徑>`，不改全域環境。每個子程序以引數陣列啟動，不把路徑或 serial 拼成 shell 程式。

範例渠道字串對應本輪 Google 套件、APKFab 鏡像取得路徑；若使用其他來源應依實際情況填寫。套件名或簽章相符不表示本輪從 Google Play 直接下載。

## 檔案與失敗保留

指定輸出或 `<輸出>.manifest.json` 已存在時，啟動前就拒絕錄影。每次另建唯一的 `<輸出檔名>.scrcpy-隨機碼/` 本機 sidecar 目錄，內容包括：

- `command.local.json`：原始版本查詢、錄影 argv、ADB 環境覆寫、目標／暫存路徑、請求秒數、錄影前套件 metadata 與操作者填寫的範圍；失敗時也保留上下文。
- `version.stdout.log`、`version.stderr.log`：原始工具版本輸出。
- `record.stdout.log`、`record.stderr.log`：原始錄影診斷。
- `version.result.json`、`record.result.json`：各子程序開始／結束時間、退出碼或逾時／中斷狀態；未知退出碼保留 null，不回填成功。
- `recording.partial.mp4`：scrcpy 直接寫入的絕對路徑；失敗時保留，不重新取樣或覆蓋。

成功退出並通過 MP4 `ftyp` 標頭檢查後，工具以獨占建立方式將暫存 bytes 保存為指定輸出，再獨占建立 manifest；錄影期間出現同名檔也不覆寫。成功寫入 manifest 後才嘗試刪除暫存副本，保留命令與日誌。若本機複製中途失敗，指定輸出可能是部分副本，原始暫存片段仍保留；若 manifest 失敗，媒體及暫存仍保留。失敗訊息提供 sidecar 目錄，原始 stdout／stderr 不印到終端，也不自動重試。

這些命令與日誌可能含裝置識別、本機路徑或視窗資訊，僅留在 `outputs/` 等本機原始證據目錄，不直接提交 Git 或貼到公開紀錄。manifest 遮去 argv 中的原始 serial，保留既有 `device_ref` 雜湊；精確 argv 與日誌另以路徑、大小及 SHA-256 引用。原始媒體同樣先在本機保留，分享前另做個資審核與遮蔽副本，不改原檔。

## 證據界線

manifest 記錄 scrcpy `--version`、本輪 `scrcpy.exe` 的 SHA-256、原始命令 sidecar 雜湊、錄影方式、請求秒數及未驗證欄位。`started_at` 是主機呼叫 scrcpy 前的時間，不是首幀到達時間。執行檔雜湊不是 portable ZIP 雜湊，單獨不能證明整套工具的官方來源；下載包來源應另保留原始下載收據。

`scope.release` 延用 ADB `dumpsys package` 的 APK `versionName`。例如 APK 為 `0.43.3`、登入 UI 顯示 `0.43.3.18` 時，工具仍填 `0.43.3`；UI 版本須另外以實際截圖及來源說明補證，不冒充已由套件 metadata 讀到。

目前 MP4 檢查只有 `ftyp`，不包含 ffprobe 時長／尺寸／音軌檢查或 ffmpeg 完整解碼。`actual_duration_seconds` 保持 null，`full_decode_verified`、`visual_completeness_checked`、`game_mechanics_verified` 仍為 false。另行核對實際時長、尾幀、完整解碼，以及是否從開戰前錄到勝敗／結算；錄到中途回合的片段仍可保留為部分觀測，但不能當作完整結局。

此工具不會改動 `data/`，不會自行建立來源或戰鬥觀測，也不從畫面數字推導傷害、技能或結算公式。
