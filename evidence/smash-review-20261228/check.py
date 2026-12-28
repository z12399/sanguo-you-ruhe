"""只核對已存在的闖天關彙總。一般執行讀版本庫，--cache 可比對原始的兩份 JSON。"""
import argparse
import csv
from collections import Counter
import io
import json
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
E = HERE.parent
STUDY = E / "smash-invest-20261228"
CFG = E / "client-resources/runtime-cache-google-20261031/assets/config"
CAP = 166


def read(path):
    return path.read_text(encoding="utf-8-sig")


def load(path):
    return json.loads(read(path))


cards = {c["instance"]: c for c in load(E / "roster-20261226/cards.json")["cards"]}
hi = load(STUDY / "high-floors.json")
base = load(STUDY / "base.json")
sites = {int(x["id"]): x for x in hi["teams"]}
common = ElementTree.parse(CFG / "CommonConfig.xml")
costs = common.find(".//InscriptionCost")
ranks = {int(x.get("id")): int(x.get("rare"))
         for x in ElementTree.parse(CFG / "Inscription.xml").iter("Inscription")}


def cost_change(key, new_id):
    old_id = cards[key]["card"]["inscription"]
    return int(costs.get(f"L{ranks[new_id]}")) - int(costs.get(f"L{ranks[old_id]}"))


def resolve(member):
    def identity(key, c):
        d = c["card"]
        return c["tw"], d["stars"], 77 if key == "card298" else d["level"], c["ins_tw"]
    wanted = tuple(member[k] for k in ("name", "star", "level", "ins"))
    matches = [k for k, c in cards.items() if identity(k, c) == wanted]
    assert len(matches) == 1, (wanted, matches)
    return matches[0]


def website(g):
    row = sites[g]
    return tuple(map(resolve, row["team"])), row["sid"], row["gate"]


def cost(team):
    return sum(cards[k]["cost"] for k in team)


# 假設裝備或升星的欄位與 12/28 留下的快取鍵完全相同。裝備的進化門檻另核對。
options = {
    "合道": ("card224", {"ins": 2302}),
    **{f"沙{s}": ("card298", {"st": s}) for s in (2, 3, 5)},
    "滅吳": ("card145", {"lv": 80, "rune": 6706}),
    "精銳": ("card145", {"lv": 80, "rune": 6761}),
    "呂布5": ("card191", {"st": 5}),
}
columns = "樣本 敵陣 原隊 原兵法 首放 選項 新兵法 新首放 原統率 新統率 原勝場一 原勝場二 原勝場三 新勝場一 新勝場二 新勝場三".split()


def extract(folder):
    """從已存在的彙總鍵取交集。找不到對照的格子不填零、不用其他隊的成績。"""
    screen = load(folder / "up.json")
    confirmed = load(folder / "conf.json")
    rates = {}
    scores = {}
    for label in ["基準", "鞠義 5★64（衛道!）改合道#", "童淵 滅吳", "童淵 精銳",
                  "呂布→5★", "沙摩柯→2★", "沙摩柯→3★", "沙摩柯→5★"]:
        for team, sid, turn, g, floor, wall, lv, pct in screen[label]:
            assert (wall, lv) == (45000, 60)
            t = tuple(team), sid, turn
            rates[g, floor, t] = pct
            if label == "基準":
                scores.setdefault(g, {}).setdefault(t, {})[floor] = pct
    for key, pct in confirmed.items():
        team, sid, turn, g, floor, wall, lv = json.loads(key)
        if (wall, lv) == (45000, 60) and floor in (150, 170, 190):
            rates[g, floor, (tuple(team), sid, turn), 200] = pct

    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(columns)
    for n, floors in [(60, (150, 175)), (200, (150, 170, 190))]:
        for g in sorted(sites):
            # 200 場組照 conf.py 的基準選擇，並列時按 JSON 次序。60 場組鎖網站隊。
            original = website(g) if n == 60 else max(scores[g], key=lambda k: sum(scores[g][k].values()))
            team, sid, turn = original
            tests = {}
            for label, (old, patch) in options.items():
                if old in team:
                    new = old + "|" + json.dumps(patch, sort_keys=True)
                    tests[label] = tuple(new if k == old else k for k in team), sid, turn
            if n == 200:
                for start in (3, 4, 5):
                    tests[f"修葺{start}"] = team, 12, start
            for label, changed in tests.items():
                total = cost(team)
                new_total = total + (cost_change("card224", 2302) if label == "合道" else 0)
                if new_total > CAP:
                    continue
                wins = []
                for t in (original, changed):
                    for f in floors:
                        key = (g, f, t) if n == 60 else (g, f, t, 200)
                        if key in rates:
                            value = rates[key] * n / 100
                            assert abs(round(value) - value) < 1e-6
                            wins.append(round(value))
                    if n == 60:
                        wins.append("")
                if len(wins) == 6:
                    writer.writerow([n, g, " ".join(k[4:] for k in team), sid, turn,
                                     label, *changed[1:], total, new_total, *wins])
    return out.getvalue()


def report():
    assert len(sites) == 26 and hi["samples"] == 500 and hi["floors"] == [150, 160, 170, 180]
    fixed = {g: website(g) for g in sites}
    for g, (team, sid, turn) in fixed.items():
        assert len(set(cards[k]["card"]["id"] for k in team)) == len(team) <= 8
        assert cost(team) <= CAP and json.dumps([team, sid, turn]) in base[str(g)]
    assert ranks[2302] == 7 and all(cost_change(k, 2302) == 1 for k in ("card224", "card150"))
    assert all(cards[k]["card"]["evolve"] == 5 for k in ("card224", "card150"))
    assert all("card150" not in x[0] for x in fixed.values())
    blocked = sorted(g for g, (t, _, _) in fixed.items() if "card224" in t and cost(t) == CAP)
    assert blocked == [203, 311]
    print("合道直接超額", blocked)
    for g, source in ((112, 203), (201, 201)):
        rates = base[str(g)][json.dumps(fixed[source])]
        print("保留衛道替代還魂", g, "參照", source, rates["130"], rates["145"])
    print("每次重打固定勝率，26 組等權。301＋311、303、308～310 各占預期敗場的百分比")
    for i, f in enumerate(hi["floors"]):
        burden = {g: 100 / row["rates"][i] - 1 for g, row in sites.items()}
        print(f, *(round(100 * sum(burden[g] for g in groups) / sum(burden.values()), 1)
                   for groups in [(301, 311), (303,), (308, 309, 310)]))
    checks = {}
    totals = Counter()
    for row in list(csv.reader(read(HERE / "pairs.csv").splitlines()))[1:]:
        n, g = map(int, row[:2])
        team = tuple("card" + v for v in row[2].split())
        sid, turn, label = int(row[3]), int(row[4]), row[5]
        sid2, turn2, old, new = map(int, row[6:10])
        assert n in (60, 200) and json.dumps([team, sid, turn]) in base[str(g)]
        assert old == cost(team) and new == old + int(label == "合道") and new <= CAP
        if label.startswith("修葺"):
            assert n == 200 and sid2 == 12 and label == f"修葺{turn2}"
        else:
            assert options[label][0] in team and (sid, turn) == (sid2, turn2)
        key = n, g, label
        assert key not in checks
        before = [int(v) for v in row[10:13] if v]
        after = [int(v) for v in row[13:16] if v]
        assert len(before) == len(after) == (2 if n == 60 else 3)
        assert all(0 <= v <= n for v in before + after)
        checks[key] = before, after
        if n == 60:
            assert (team, sid, turn) == fixed[g]
            for i, (a, b) in enumerate(zip(before, after)):
                totals[label, i] += b - a
        elif g in (301, 303, 309, 311, 317):
            print("170 關", g, label, before[1]/2, "→", after[1]/2)
    print("固定網站隊 150、175 關，等權平均勝率變化（百分點）")
    for label, (k, _) in options.items():
        eligible = {g for g, (t, _, _) in fixed.items() if k in t and cost(t) + int(label == "合道") <= CAP}
        assert eligible == {g for n, g, x in checks if n == 60 and x == label}
        print(label, len(eligible), *(round(totals[label, i] * 100 / (60 * len(sites)), 2) for i in (0, 1)))
    print("已核對", len(checks), "組對照")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="含 12/28 up.json、conf.json 的舊資料夾")
    args = parser.parse_args()
    if args.cache:
        assert extract(args.cache) == read(HERE / "pairs.csv")
        print("原始彙總與 pairs.csv 相符")
    report()
