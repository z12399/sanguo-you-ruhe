# 持久唯讀記憶體通道

日期：2026-10-31。目的為縮短已授權研究AVD的唯讀採集時間。來源為 [`reader.c`](../tools/android-readonly-memory/reader.c)、[`build.ps1`](../tools/android-readonly-memory/build.ps1)及 [`read_only_memory.py`](../src/sanguo/read_only_memory.py)。此工具沒有登入、戰鬥操作、hook、ptrace、遊戲記憶體寫入、安裝app或SELinux設定接口。

## 固定目標與部署

僅接受 `emulator-5582`／`SanguoResearch11`／`org.longs.cardgame.google`。build使用NDK27.1.12297006的 `x86_64-linux-android30-clang.cmd`，開啟編譯警告及stack protector／RELRO。來源在Git，二進位及build收據只留 `outputs/android-readonly-memory/`。

```powershell
& .\tools\android-readonly-memory\build.ps1 -Deploy
```

部署檢查研究AVD、將新helper推到 `/data/local/tmp/sanguo-readonly-memory-v1` 並設權限700，再唯讀執行固定 `sha256sum`；hash及回傳檔名均須符合本機產物，才回報成功。不修改遊戲檔案。未加 `-Deploy` 時只編譯；`-VerifyDeployed` 只驗證既有部署，不重新push／chmod。host與helper都需要現有OS讀取權限；沒有自動root、改權限、繞過讀取失敗的動作。

C程式只接受一個十進位PID參數。先讀 `/proc/PID/cmdline`，第一個NUL結尾字串必須完全等於上述package，才用 **O_RDONLY** 開 `/proc/PID/mem`。啟動時綁定 `/proc/PID/stat` 的starttime，開mem前後及每次pread前後核對，PID被重用、程序離開或package不符皆不提供記憶體資料。C端沒有socket、ptrace、kill、process_vm_writev或可指定其他檔案的接口。`write` 只將協定header／成功資料寫到stdout。

## 二進位協定

成功開啟並核對目標後，stdout先回4 bytes `SGR1`。stdin持續收12 bytes的LE `{u64 address,u32 count}`，count限制1..1MiB且位址須能表示為正signed64 pread offset。每次回LE `{i32 errno,u32 returned_count}`，再接returned_count bytes；成功errno0且長度等於要求，失敗正errno且長度0。短pread亦算失敗，不把部分bytes當成功。EOF結束helper，截斷request拒絕；沒有UID、位址或資料的錯誤文字輸出。

本機實測發現Windows版adb.exe的 `exec-out` 只傳stdout，無法把持久stdin request送到helper；`exec-in`不回stdout。`shell -T`的Windows stdin路徑仍會轉換LF並於0x1a截斷，因此不能可靠傳任意packed LE資料。失敗嘗試與256 byte無帳號echo測試均保留本機。

最終host先用固定ADB CLI驗證AVD、唯一PID及maps；**資料通道連到本機ADB server的127.0.0.1:5037**，只請求固定 `host:transport:emulator-5582` 與該helper的 `exec:` 服務，避開Windows adb.exe文字stdin。元資料CLI也明示同一host／port。這是雙向使用同一ADB傳輸服務，不是遊戲內network接口；C helper仍完全沒有network。沒有對外位址、ADB forward或任意遠端命令API。

## Python接口

```python
from sanguo.read_only_memory import AdbReadOnlyMemory, ReadBudgets
from sanguo.live_battle_snapshot import LiveBattleSnapshot

# pid/base來自當次已核對的本機程序來源，勿寫進Git。
with AdbReadOnlyMemory(adb_path, pid, budgets=ReadBudgets(
    max_requests=100000, max_bytes=256 * 1024 * 1024,
)) as reader:
    result = LiveBattleSnapshot(reader, library_base).snapshot(retries=0)
```

`reader(address,n)`／`reader.read(address,n)` 只回精確bytes；失敗丟固定碼 `ReadOnlyMemoryError`，不帶程序位址或device原文。callback與[戰鬥快照解碼器](live-battle-snapshot.md)相容。此通道本身只負責受限IO，不把任意地址解釋成遊戲物件，也不掃heap。

v2每次建立session都先唯讀查固定helper的SHA與檔名，必須等於來源常數 `HELPER_SHA256=af71bcbd…321b1` 才開raw exec通道。`SGR1`只確認協定，不能代替來源驗證。`statistics`另存每session來源驗證旗標、helper hash及模組import當時的host source hash；後續修改磁碟檔案不會重標已載入的舊host。這是啟動前readback，不宣稱能抵抗具有root權限的第三方在hash與exec之間替換檔案。

預設啟動時讀取一次 `/proc/PID/maps` 並只保留readable範圍。也可明示 `readable_maps=ReadableMaps.from_proc_maps(pid, text)` 提供PID綁定的既有快照；提供者負責其取得時間與來源。每次請求先驗完整範圍均可讀，跨連續可讀mapping可接受，跨gap或不可讀頁面則拒絕。Android x86 maps尾端的高位不可讀映射不會讓整份maps解析失敗，但host仍拒絕超出signed pread offset的請求。

maps是取樣範圍而非持續鎖定的OS保證。新配置或mmap不會自動擴張範圍；遇到範圍外資料需由呼叫端重新取得maps並建立新通道，不能默默解除限制。PID starttime於helper每次請求再核對；不因原來的PID號碼相同便接受另一個程序生命週期。

raw通道建立使用monotonic絕對期限：connect、send與每次recv都用剩餘時間，持續滴送OKAY字元不能重設期限。每個正常read請求另有最多25秒的總期限，包含送出、framing及完整資料收取。可以明示更短deadline；並行read立即拒絕，以免等待另一請求後把期限拉長。總請求數／bytes是該通道的累計預算；transport／remote錯誤、逾時或預算用完後不可續用。純輸入／maps範圍驗證拒絕不送IO，可由呼叫端修正輸入。`close`／abort只關本機ADB socket，令helper收EOF並結束；不向遊戲PID傳送任何signal。

## 狹義驗證

13個mock測試涵蓋固定AVD／PID、PID綁定maps、permissions／gap／數值範圍、累計預算、fragmented header及partial write、錯magic／errno／長度、短deadline、並行拒絕和關閉tunnel。v2加入錯helper hash／檔名／額外輸出拒絕，以及30ms逐byte滴送、40ms絕對握手期限的回歸案例。底層raw tunnel也在連線前拒絕文字PID，不能藉該內部建構入口帶入命令字串。測試不讀真帳號。

實機僅重讀已核對 `Card.getMaxLevel` 的20 bytes原生程式碼，沒有讀庫存或UID。原v1的100次讀取皆符合既有SHA，中位0.84ms；3次spawn-dd對照中位51.53ms，約61倍。當時remote helper hash是人工單次核對，不能當逐session證明。[原公用收據](../evidence/read-only-memory-channel-20261031.json)與v1原碼保持不變。

[v2收據](../evidence/read-only-memory-channel-v2-20261031.json)另驗兩個全新session、各5次20B讀取，皆通過每session的helper來源檢查並符合getter hash；build的唯讀既有部署驗證也通過。本輪未重新push、未重跑或重標先前477／4332等作用中表或Replay採集。C與binary均未修改。先前C缺PID、非數字PID、其他package三條拒絕案例仍按原版本來源保留。

效能數字只代表單台AVD與小型code read，不是所有讀量或實戰校準的效能保證。所有含PID、載入基址或raw maps的收據只放 `outputs/android-readonly-memory/`，不可提交Git；公用收據只保留來源／二進位／程式hash、計數與耗時摘要。
