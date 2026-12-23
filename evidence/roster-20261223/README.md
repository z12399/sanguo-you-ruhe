# 持有資料快照 2026-12-23

給人看的整理在 [目前持有](../../docs/owned-now.md)。這裡放資料和產生它的程式。

| 檔案 | 內容 |
|---|---|
| [cards.json](cards.json) | 321 張卡的完整數值（模擬用）。uid 只是快照內的順序，不是帳號資料 |
| [items.json](items.json) | 道具、16 種兵法的等級與升級費用、備用銘文、卡魂 |
| `camps.json`、`tail.md` | 產生文件時用的勢力對照和固定段落 |
| `build.py` | 由快照產生 cards.json，並列出和 12/18 的差異 |
| `read_tables.py` → `build_items.py` | 讀道具與兵法等表，整理成 items.json |
| `render.py` | 產生 docs/owned-now.md |

- 來源：研究模擬器 emulator-5582 的遊戲，只讀記憶體。本機快照在 `outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261223/`，不入 Git；含帳號編號的原始檔只留在本機。
- 畫面核對：卡牌總數、背包道具、備用銘文數量、16 種兵法的等級與升級費用、14 種卡魂，全部一致。勳章、令牌、虎符、玄玉、龍鱗只讀了記憶體。
- 暈眩、修葺、禁言、繳械、封印的升級費用取自遊戲記憶體裡的現用表。扣哪種貨幣是讀升級按鈕的程式得到的：暈眩扣元寶，另外四種扣水晶，其餘扣銅錢。
