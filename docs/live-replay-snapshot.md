# 讀取原生初始 Replay 備份

`LiveReplaySnapshot` 只使用呼叫者提供的 `memory_reader(address, n)`，不讀帳號檔、不連網、不呼叫遊戲函數，也不寫記憶體。指定程式為 Google Android AArch64 0.43.3／102；快取配置是否生效與伺服器等價性另行驗證。

```python
from sanguo.live_replay_snapshot import LiveReplaySnapshot

capture = LiveReplaySnapshot(memory_reader, library_base).snapshot()
if capture["status"] == "completed":
    initial = capture["state"]
```

來源是 `ClientInfoManager` 已確認的靜態物件（VA `0x126d590`）內 `+0x1908` 的 `BattleReplay`，並先核對 singleton GOT、初始化 guard 及九段原生程式指紋。普通開戰與三條魔王開戰函數都把雙方完整 `BattlePlayerInfo`、64-byte Card 向量和原 response RNG 複製至此；這不是從當前場上卡反推初始值，也沒有掃描 heap。

Replay 含 down BP、up BP、原亂數帶、SpecialInfo、已記錄的兵法使用回合及時間。`saveReplayClient` 最後透過 Android JNI 的 UserDefault key `replay` 保存 JSON；此 ELF 的 `saveJsonToText` 為空函數，不能僅憑 `UserDefault.xml` 字串就聲稱存在獨立 Replay 檔。

## 公開資料與隱私

- `state.players.down/up.cards[].card` 含完整十四個原生 JSON 欄位：uid、id、attack、hp、level、exp、stars、bless、inscription、rune、skin、evolve、lucky、locked。非有限 float32 拒絕；未知 `+0x3a` 另列，沒有替換成0。
- uid0保留0。非零 Card UID 跨雙方使用相同匿名序號；不同 UID 保持不同序號，每張記錄另有 `instance_alias=side+slot`，不因 UID 相同而合併實例。Strategy UID、playerid、serverid 各自使用獨立匿名命名空間。
- 七個 BP 數值保存在 `fields`。其中 `0x18` 是匿名 playerid、`0x2c` 是匿名 serverid；其他為原值。`0x1c` 是角色 level、`0x20` 是 icon、`0x24` 是初始城牆 HP、`0x28` 是兵法開始回合；`0x60` 尚無原生 JSON 對應鍵。
- Strategy 保留匿名 uid、id、level、exp、locked。Card／Strategy 及 DateTime 的 padding 僅參與一致性檢查，不公開原 bytes；原角色名與名字的 std::string header 完全不讀。
- SpecialInfo 明確只有 ExtraCard、VictoryCondition 兩個 list，加上 Dialog；另有獨立的兵法指令回合 list，沒有虛構第四個 list。

`includePrivate=True` 才附加原 UID、原 playerid／serverid 及絕對位址，結果標記 `do_not_publish_or_commit`。這份私有診斷禁止提交；預設公開結果不含它，也不包含回呼例外訊息。

時間只公開已由 `DateTime::createToJson` 證實的六個 signed16 欄位，不推定日期是否合法、時區或戰鬥開始時間。尾四 bytes 只比對、不輸出。原生保存 JSON 時會更新時間，因此它不能單獨證明 encounter 身分。

## 一致性與限制

第一輪解碼後，第二輪重讀所有已讀的原生程式、GOT、guard、向量／list headers 與已知 payload。任何差異回傳 `torn`；短讀、容器超額、錯鏈、錯指紋或未知結構回傳 `error`，均不帶 `state`。空 Replay 或尚未初始化的 singleton 回傳 `not_available`。可明示有限次 `retries`，但穩定雙讀仍不等於原子快照或排除 ABA。

容器與總讀取量受 `ReplayBudgets` 控制。原亂數帶保留全 bytes 及 signed-byte 解讀；若不在既有執行器的1至100子域，會明確標示，沒有改寫亂數。

`completed` 表示此份備份在讀取期間相符，不表示整場戰鬥或實服校準完成。Replay 本身沒有 boss 覆寫 tuple、模式 turn 上限與可靠 encounter 身分，必須由另外已知根的戰鬥快照或具來源的呼叫者輸入補齊。非空兵法命令保留原有序數列，不自動套用時間表。原生 JSON 未保存的 BP `+0x60`、Dialog 與 Card `+0x3a`，仍由後續適配器逐項檢查，不能默默歸零。

位址、函數雜湊及欄位依據見 `native-live-replay-source-0433-20261031.json` 與 `native-live-replay-metadata-0433-20261031.json`；小型記憶體測試與程式指紋見 `native-live-replay-check-20261031.json`。開發本 decoder 未操作真實帳號或 AVD，單元測試全部使用人工記憶體。
