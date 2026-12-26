# 軍團副本六關：證據（2026-12-22）

結論與陣容見[報告](../../docs/guild-instance-20261222.md)。全部是**模擬**，沒有實戰紀錄，也沒有進遊戲查看。

- 執行環境：手機 A52s 原生執行器（同 `evidence/phone-native-sim-20261202`）。技能與卡片用 10/31 版設定檔，六關敵方用 12/01 版 `GuildInstanceLevelInfo.xml`，持卡用 12/18 快照。12/17 改版沒有核對。
- 假設（客戶端看不到的值）：首領滿血＝設定檔 `baseHP`、敵方兵法第 7 回合起、我方城牆 45,000、回合上限 40。
- 關卡寫 g1～g6。設定檔編號是 1100～1105，和邪神董白 1100、張遼 1101 撞號，不可混用。
- 銘文名省略驚嘆號：「幻化」＝幻化!、「悟法」＝悟法!。

## 檔案

| 檔案 | 內容 |
|---|---|
| `final-y-wu-g15.json`、`final-yw4-g15.json` | 第 1～5 關陳武版（原主推，現為備案），復生第 3、第 4 回合起 |
| `final-yw-stress.json`、`final-yw-alt.json` | 同一隊的壓力測試、換卡比較；其中「敵 90 級、120 級」無效，這五關敵卡升級不加數值 |
| `final-now-g15.json`、`final-tue-g15.json` | 現用隊、週二早場隊 |
| `final-y-g15.json`、`x-a4.json` | 第 2 張用張郃的前一版、張郃版的起始回合 |
| `final-g6w.json` | 第 6 關五隊複驗（主推、備案、對照） |
| `final-g6w-sense.json`、`-alt`、`-up`、`-x` | 第 6 關敏感度、換卡與兵法、升級、陳武與王越星級 |
| `final-g6w-ref.json`、`final-g6-cross.json` | 第 6 關隊打前五關、前五關隊打第 6 關 |
| `recheck-and-sweep.json` | 獨立重跑（全新種子）；第 6 關主推隊逐格換全部持卡的補掃 |
| `small-change-team.json` | 第 1～5 關主推「現用隊小改版」：兩種起始回合、換卡、壓力測試、對照隊；第 6 關敵方攻擊放大 |
| `trace-small-change-win.txt`、`trace-now-early-loss.txt` | 小改版五關獲勝場次；現用隊第 3 關提早輸三場、第 5 關失敗三場（含一場獲勝） |
| `small-on-g6.json` | 12/26 補測：第 1～5 關主推隊直接打第 6 關（0 勝） |
| `trace-now-fail.txt` | 現用隊失敗場次逐回合 |
| `trace-g1-g5-win.txt`、`trace-g6.txt` | 建議隊獲勝場次；第 6 關一勝、一場開場被滅、兩場時間到 |

- 每隊列打死場數、打死回合分布、沒打死的平均傷害；複驗批次另列沒打死的每一場 `[種子, 回合, 傷害]`。
- 傷害可能是負數（例如 -600）：首領的生命上限在場上被加高，傷害以原始滿血計算。
- 追蹤用電腦端引擎跑同一份輸入，抽查的場次和手機批次結果一致。

## 重跑

先設環境變數 `SG_PHONE`（手機序號）。用法見 `tools/phone-native/guild_instance.py`、`tools/phone-native/trace_guild.py` 開頭說明。種子與隊伍都在各 JSON 裡。
