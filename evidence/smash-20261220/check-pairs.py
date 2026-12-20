"""從逐場結果重算同種子勝負交換及近似 95% 區間。只用 Python 標準庫。"""
import json
import sys
from math import sqrt
from pathlib import Path

here = Path(__file__).resolve().parent
filename = "order.json" if "--order" in sys.argv else "cross.json" if "--cross" in sys.argv else "pairs.json"
data = json.loads((here / filename).read_text(encoding="utf-8"))
roster = json.loads((here.parent / "roster-20261218/cards.json").read_text(encoding="utf-8"))
cards = {int(c["instance"][4:]): c for c in roster["cards"]}
for enemy, rows in data["final"].items():
    base = rows[0]["seq"]
    n = len(base)
    assert n == data["samples"]
    for row in rows:
        seq = row["seq"]
        assert len(seq) == n and set(seq) <= {"0", "1"}
        assert seq.count("1") == row["wins"]
        assert 0 <= row["wallLoss"] <= n - row["wins"]
        ids = [99 if i in (9900060, 9900070) else i % 1000 if i < 10000 else i // 10000 for i in row["team"]]
        assert len(set(cards[i]["name"] for i in ids)) == len(ids) <= 8
        assert sum(cards[i]["cost"] for i in ids) <= 166
        assert all(i == j or j not in {206, 226, 58} for i, j in zip(row["team"], ids))
        up = sum(a == "0" and b == "1" for a, b in zip(base, seq))
        down = sum(a == "1" and b == "0" for a, b in zip(base, seq))
        delta = (up - down) / n
        se = sqrt(((up + down) / n - delta ** 2) / (n - 1))
        print(enemy, row["team"], row["wins"], row["wallLoss"], up, down,
              f"{delta * 100:+.1f} ± {196 * se:.1f} pp")
