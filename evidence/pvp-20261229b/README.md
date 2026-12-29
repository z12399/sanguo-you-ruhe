# A 卡競賽：只針對榜首三隊雙吞的克制隊（2026-12-29 晚）

結論在 [docs/pvp-acard-20261229.md](../../docs/pvp-acard-20261229.md)。對手用 `../pvp-20261229/real.py` 的真實陣容。

- `peak.py`：工具。預設 80 級滿星、玩家 76 級；隊伍寫法 `卡.銘文.等級.星★`。
- `c1.py` 九條路線；`c2.py` 逐格換銘文；`c3.py` 合併後試後段卡與站位；`c4.py` 逐項降級、防守、滿級榜首、兵法時機；`c5.py` 只用現有卡與背包銘文；`c6.py` 定稿四步驟複驗（報告用這批）。
- `summary.py` 彙整成 `results.json`。
- 重跑：`PYTHONIOENCODING=utf-8 PVP_WAIT=60 python -u evidence/pvp-20261229b/c6.py a`。手機要空著、電量 40% 以上。
