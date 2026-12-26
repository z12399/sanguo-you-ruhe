"""核對網站主推隊與最近一次已提交的持卡快照。只讀，不改攻略與模擬。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def clean(text):
    return re.sub(r"[\s!！]|（[^）]*）", "", text).replace("無銘文", "無")


def main():
    path = max((ROOT / "evidence").glob("roster-20??????/cards.json"))
    data = read(path)
    owned = {}
    for item in data["cards"]:
        card = item["card"]
        key = (card["stars"], card["level"], clean(item["ins_tw"]))
        owned.setdefault(item["tw"], set()).add(key)
    failures = []
    slots = 0
    for target in sorted((ROOT / "site/data/targets").glob("*.json")):
        teams = [t for t in read(target)["lineups"] if t.get("recommended")]
        if len(teams) != 1:
            failures.append(f"{target.stem} 主推隊數量 {len(teams)}")
            continue
        for c in teams[0]["cards"]:
            slots += 1
            need = (c["star"], c["level"], clean(c["inscription"]))
            options = owned.get(c["name"], set())
            if need not in options:
                failures.append(f"{target.stem} {c['name']} 需求 {need}，持有 {sorted(options)}")
    print(f"{data['captured']} 持卡，主推隊共 {slots} 格，差異 {len(failures)}")
    for msg in failures:
        print(msg)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
