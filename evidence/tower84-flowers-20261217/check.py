"""核對塔 84 多花魂的分組、種子、出場與勝場計數。Python 3.10+。"""
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def check():
    events = defaultdict(dict)
    for r in rows("events.csv"):
        key = r["batch"], r["variant"]
        seed = int(r["seed"])
        turn, win = int(r["first77_internal"]), int(r["win"])
        assert seed not in events[key] and win in (0, 1)
        assert turn >= 0 or (turn == -1 and win)
        events[key][seed] = (turn, win)

    starts = {"fix": 1510000, "front": 1520000, "hold": 1530000,
              "fast": 1530000, "final": 1540000}
    target = json.loads((ROOT / "targeted.json").read_text(encoding="utf-8"))
    assert sorted(seed for seed, (t, _) in events["multifix0", "0"].items()
                  if t == 5) == target
    checked = set()
    total = 0
    for r in rows("summary.csv"):
        key = r["batch"], r["variant"]
        assert key not in checked
        checked.add(key)
        stage = key[0].removeprefix("multi").rstrip("0123456789")
        n = int(r["n"])
        total += n
        order = r["order"].split("→")
        flowers = r["flowers"].split("、")
        assert len(set(order)) == len(order) == 8
        assert "女兵" in flowers and 1 <= len(flowers) <= 3
        assert set(flowers) <= set(order) and "諸葛果" not in flowers
        if stage == "targ":
            assert int(r["seen77"]) == n == len(target)
            continue
        z = events.pop(key, {})
        assert all(starts[stage] <= seed < starts[stage] + n for seed in z)
        assert int(r["seen77"]) == sum(t >= 0 for t, _ in z.values())
        assert int(r["early77"]) == sum(0 <= t <= 6 for t, _ in z.values())
        wins = [t for t, w in z.values() if w]
        assert int(r["wins"]) == len(wins)
        assert int(r["early_wins"]) == sum(0 <= t <= 6 for t in wins)
        assert int(r["late_wins"]) == sum(t > 6 for t in wins)
        assert int(r["no77_wins"]) == wins.count(-1)
    assert not events
    print(len(checked), total)


if __name__ == "__main__":
    check()
