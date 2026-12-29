# 競技場 A 卡以下模式的模擬（2026-12-29）

結論在 [docs/pvp-acard-20261229.md](../../docs/pvp-acard-20261229.md)。對手是假設隊，不是真實玩家。

- `acard.py`：八種假設對手（FOE）、三個練度（TIERS）、`go()` 比較；底層用 `../pvp-20261228/pvp.py`。
- `a1.py` 連動鏈與兵法；`a2.py` 逐張拿掉與換位；`a3.py` 換鬆的格子；`a4.py` 11 種兵法（s）、銘文（i）；`a5.py`、`a6.py` 組合與站位；`a7.py` 複驗（v）、升級（l）、防守（d）；`a8.py` 最省升級（m）、防守（d）、對手換兵法（r）；`a9.py` 什麼都不升的版本。
- `a1`～`a4` 沒有「同隊鏡像」這個對手，總平均不能和後面直接比。
- `summary.py`：把 `outputs/pvp/*.pkl` 彙整成 `results.json`，並印定稿隊三批種子的平均。
- 重跑：`PYTHONIOENCODING=utf-8 PVP_WAIT=60 python -u evidence/pvp-20261229/a8.py m`。手機要空著、電量 40% 以上。
