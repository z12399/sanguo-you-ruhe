# 持有資料快照 2027-01-02

給人看的整理在 [目前持有](../../docs/owned-now.md)。取代 [12/25 版](../roster-20261225/README.md)；程式相同，只改日期、路徑，並多列七階銘文。

| 檔案 | 內容 |
|---|---|
| [cards.json](cards.json) | 347 張卡的完整數值（模擬用）。uid 只是快照內的順序，不是帳號資料 |
| [items.json](items.json) | 道具、16 種兵法、備用銘文、卡魂 |
| `build.py`、`read_tables.py`、`build_items.py`、`render.py`、`camps.json`、`tail.md` | 產生上面兩個檔與文件的程式和固定段落 |

- 來源：研究模擬器 emulator-5582 的遊戲（0.43.3.27），1/2 約 07:35，只讀記憶體。本機快照在 `outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20270102/`，不入 Git；含帳號編號的原始檔只留在本機。
- 畫面核對：元寶 5,311、銅錢 69,549,202、水晶 26,512、三種禮券、玩家 76 級、VIP3、抽卡獎勵進度 263,200。卡片沒有逐張對畫面；讀法與 12/23 相同，那次全部對過。
