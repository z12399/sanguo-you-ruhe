"""在任何目錄用 Python 3 執行。逐種子重算五組敵陣、勝負交換與孫堅分組。"""
from collections import Counter
import json
from pathlib import Path

data = json.loads(Path(__file__).with_name("multi.json").read_text("utf-8"))
assert data["count"] == sum(p["n"] * sum(p["candidates"].values()) for p in data["stages"]) + len(data["confirm"]) * data["confirm_n"] + sum(data.get("extra_counts", {}).values())
samples = data["stages"][-1]["n"]
assert len(data["hidden301"]) == samples
for enemy, rows in [*data["validation"].items(), ("300-confirm", data["confirm"]), *data.get("extra", {}).items()]:
    if enemy.endswith("-confirm"):
        samples = data["confirm_n"]
    elif enemy.endswith("-extra"):
        samples = data["extra_n"]
    enemy = enemy.split("-")[0]
    base = next(r for r in rows if r[1:3] == data["base"][enemy])
    print(enemy, "wins strategy wall_losses flips_to_win flips_to_loss lineup")
    for wins, strategy, team, bits, broken in rows:
        assert len(bits) == samples and set(bits) <= {"0", "1"}
        assert bits.count("1") == wins and 0 <= broken <= samples - wins
        cards = [data["cards"][str(i)] for i in team]
        assert len(set(c["name"] for c in cards)) == len(cards) <= 8
        assert sum(c["cost"] for c in cards) <= 166
        assert sum(i >= 1000 for i in team) <= 3
        for i, c in zip(team, cards):
            if c["instance"] in {99, 206, 226, 58, 159}:
                assert i == c["instance"]
        flips = Counter(zip(base[3], bits))
        print(wins, strategy, broken, flips["0", "1"], flips["1", "0"], team)
    if enemy == "301" and samples == len(data["hidden301"]):
        for combo in sorted(set(map(tuple, data["hidden301"]))):
            ids = [i for i, pair in enumerate(data["hidden301"]) if tuple(pair) == combo]
            print(combo, "base/best/n", *[sum(int(r[3][i]) for i in ids)
                                        for r in (base, rows[0])], len(ids))
