# 競技場 A 卡以下模式的模擬（2026-12-29）

這裡是 70 級重傷隊的研究，[報告的歷史版本](https://github.com/z12399/sanguo-you-ruhe/blob/4bded26/docs/pvp-acard-20261229.md)用這批；現行結論改用 [pvp-20261229b](../pvp-20261229b/)，但真實陣容 `real.py` 仍在這裡。

## 第二輪：對真實排行榜

- `real.py`：12/29 16:10 英雄榜第 1～14、16 名的陣容（只有名次，沒有名字）；`fight()` 比較各隊。第 8、11 名和第 7 名相同，不重複測。
- `anti.py`：重傷隊的挑選與複驗。報告的三個步驟是 `FIN5`，跑法 `anti.py 5`（進攻）、`6`（防守）；`G` 是對手兵法改第 4～6 回合起。`FINAL` 是王元姬 60 級的版本。
- `ablate.py` 第 5 名那隊逐項拆解；`matrix.py` 真實隊互打；`now.py` 目前掛的防守隊；`trace.py` 逐半回合追蹤；`pc.py` 電腦小批。
- `summary_real.py` 把 `outputs/pvp/*.pkl` 彙整成 `results-real.json`。探索批（`r2`、`r3`、`r7` 等）的隊名是縮寫，只留數字供對照。
- 重跑：`PYTHONIOENCODING=utf-8 PVP_WAIT=60 python -u evidence/pvp-20261229/anti.py 5`。手機要空著、電量 40% 以上。

## 第一輪：對假設隊（已被第二輪取代）

- `acard.py`：八種假設對手（FOE）、三個練度（TIERS）、`go()` 比較；底層用 `../pvp-20261228/pvp.py`。
- `a1.py`～`a9.py`：連動鏈、逐張拿掉、換位、兵法、銘文、升級、防守。`a1`～`a4` 沒有「同隊鏡像」，總平均不能和後面直接比。
- `summary.py`：彙整成 `results.json`。
