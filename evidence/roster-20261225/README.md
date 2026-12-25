# 持有資料快照 2026-12-25

給人看的整理在 [目前持有](../../docs/owned-now.md)。取代 [12/23 版](../roster-20261223/README.md)；程式相同，只改日期與路徑。

| 檔案 | 內容 |
|---|---|
| [cards.json](cards.json) | 335 張卡的完整數值（模擬用）。uid 只是快照內的順序，不是帳號資料 |
| [items.json](items.json) | 道具、16 種兵法、備用銘文、卡魂 |
| `build.py`、`read_tables.py`、`build_items.py`、`render.py`、`camps.json`、`tail.md` | 產生上面兩個檔與文件的程式和固定段落 |

- 來源：研究模擬器 emulator-5582 的遊戲，12/25 約 22:00，只讀記憶體。本機快照在 `outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261225/`，不入 Git；含帳號編號的原始檔只留在本機。
- 畫面核對：王平 5★ Lv70 補刀（攻 885、血 5,780）、玩家 76 級、VIP3。其他沒有逐項對畫面；讀法與 12/23 相同，那次全部對過。
- 使用者當時正在玩，元寶、銅錢、卡數讀到的是那一刻的值（21:56 畫面是 334 張、元寶 8,427；讀取時 335 張、8,437）。
