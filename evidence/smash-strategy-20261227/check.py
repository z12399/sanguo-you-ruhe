"""僅讀舊戰績、XML 與已存在的搜尋結果。無裝置連線，無戰鬥執行。"""
import argparse
import hashlib
import json
import re
import runpy
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
XML = runpy.run_path(str(HERE.parent / "cross-mode-20261227/check.py"))
CFG = XML["CONFIG"]
load = XML["load"]
CACHES = [
    ("330-380", "07:26:23", "acc431c0a8bce0d8b6131db86fcdff89f3426d3d3e2b4dc849b133124ed51033"),
    ("360-420", "08:32:06", "ce032767ed5f62d91ee0e41379a1624c5bdf6cfbe57467901e61f0c15217854d"),
]


def levels(name):
    return {int(x.get("id")): x for x in ET.parse(CFG / (name + "Info.xml")).iter("Level")
            if x.find("Battle") is not None}


smash, rog = levels("Smash"), levels("Rog")
pools = {int(x.get("start")): {int(y.get("id")) for y in x.findall("Level")}
         for x in ET.parse(CFG / "SmashInfo.xml").iter("Section")}
shared = {i for i in pools[150] & rog.keys() if XML["core"](smash[i]) == XML["core"](rog[i])}
assert len(pools[80]) == 20 and len(pools[150]) == 26 and len(shared) == 15


def resources():
    num = ROOT / "evidence/client-resources/game-google-0.43.3/assets/config/NumberConfig.xml"
    grow = {t.get("type"): [int(x.get("Value")) for x in t.iter("Level")]
            for t in ET.parse(num).iter("GrowType")}
    items = load("evidence/roster-20261225/items.json")
    catalogue = load("site/data/catalog.json")
    costs = items["strategy_cost_by_level"]
    checked = set()
    for row in ET.parse(CFG / "Strategy.xml").iter("Strategy"):
        sid = int(row.get("ID"))
        if sid not in range(12, 17):
            continue
        x = catalogue["strategies"][sid - 1]
        item, = [r for r in items["strategies"] if r["name"] == x["n"]]
        vs = grow[row.get("param")]
        assert x["lv"] == item["level"] and vs == x["v"] and len(vs) == 60
        # 每場只能帶一種兵法。成本只從該項現有等級累加。
        paid = {lv: sum(costs[str(j)] for j in range(item["level"] + 1, lv + 1))
                for lv in (40, 50, 55, 60)}
        assert paid[60] == item["to_60"]
        assert item["currency"] == ("元寶" if sid == 16 else "水晶")
        checked.add(sid)
        print(x["n"], item["currency"], [(i, cost, vs[i - 1]) for i, cost in paid.items()])
    assert checked == set(range(12, 17))
    assert {int(x.find("Reward/Money").get("value")) for x in smash.values()} == {5}
    assert len(smash) == 89
    ranks = {int(x.get("rankstart")): int(x.find("Money").get("value"))
             for x in ET.parse(CFG / "SmashInfo.xml").iter("RankReward")}
    assert (ranks[1], ranks[31]) == (3000, 200)


def tables(cfg):
    cards = {int(x.get("ID")): x for x in ET.parse(cfg / "CardBaseInfo.xml").iter("Card")}
    skills = {}
    for x in ET.parse(cfg / "CardSkill.xml").iter("Skill"):
        if x.get("ID", "").isdigit():
            skills.setdefault(int(x.get("ID")), x)
    return cards, skills


def skill_ids(cards, slot):
    card, stars, ins = slot
    ids = [int(x.get("ID")) for x in cards[card].find(f"Skills_{stars}") if x.get("ID", "").isdigit()]
    return ids + ([ins] if ins else [])


def coverage(new_cfg=None):
    cards, skills = tables(CFG)
    if new_cfg:
        new_cards, new_skills = tables(new_cfg)
        for name in ("SmashInfo.xml", "RogInfo.xml"):
            assert (new_cfg / name).read_bytes() == (CFG / name).read_bytes()
        for name in (new_cfg, CFG):
            attrs = [x.attrib for x in ET.parse(name / "Strategy.xml").iter("Strategy")
                     if 12 <= int(x.get("ID")) <= 16]
            if name == new_cfg:
                current = attrs
            else:
                assert current == attrs

    def label(slot):
        ids = skill_ids(cards, slot)
        if new_cfg:
            assert ids == skill_ids(new_cards, slot)
            assert all(new_skills[i].get("Description") == skills[i].get("Description") for i in ids)
        desc = [re.sub(r"{[^{}]+}", "", skills[i].get("Description", "")) for i in ids]
        # 只認明列的豪氣、天罡銘文和自身帶豪氣的技能。「無視豪氣」不能計入。
        direct = any(i in (176, 2200, 2207) for i in ids)
        attached = any(re.search("附带豪气|自带豪气|自身拥有豪气", t) for t in desc)
        active = any("主动" in t.split("]")[0] for t in desc)
        return ("直接" if direct else "附帶" if attached else "未標"), active

    out = {}
    for i in sorted(pools[80] | pools[150]):
        variants = [list(map(label, lineup)) for lineup in XML["distribution"](smash[i])]
        leads = {v[0][0] for v in variants}
        head = "直接" if leads == {"直接"} else "附帶" if "未標" not in leads else "未標"
        targets = [sum(kind == "未標" and active for kind, active in v) for v in variants]
        out[i] = head, min(targets), max(targets)
    assert out[301] == ("直接", 6, 6) and out[303] == ("直接", 6, 7)
    assert out[308] == ("附帶", 2, 2)
    for start in (80, 150):
        print("首張有抗性文字", start, sorted(k for k in pools[start] if out[k][0] != "未標"))
    return out


def ceiling_signals(mark):
    data = load("evidence/smash-retest-20261226/site-teams.json")
    selected = [x for x in data["teams"] if int(x["id"]) in pools[80] and x["kind"] != "低關"]
    assert data["samples"] == 500 and len(selected) == len({x["id"] for x in selected}) == 20
    assert all(type(x["sid"]) is int and 1 <= x["sid"] <= 11 for x in selected)
    skills = load("site/data/catalog.json")["strategies"]
    baseline = {303: ("鼓舞", 900, 76.6), 301: ("復生", 100, 66.2), 306: ("石膚", 1400, 93.0)}
    for enemy, expected in baseline.items():
        team, = [x for x in selected if int(x["id"]) == enemy]
        skill = skills[team["sid"] - 1]
        assert team["gate"] == 5 and skill["lv"] == 60
        assert (skill["n"], skill["v"][-1], team["rates"][data["floors"].index(120)]) == expected
    totals = {}
    for floor in (120, 130, 140):
        idx = data["floors"].index(floor)
        losses = {int(x["id"]): 500 - round(x["rates"][idx] * 5) for x in selected}
        totals[floor] = sum(losses.values())
        groups = Counter()
        for k, n in losses.items():
            groups[mark[k][0]] += n
        print(floor, "總敗場", totals[floor], "按首將分類", dict(groups), "301、303", losses[301] + losses[303])
        if floor == 140:
            assert (groups["直接"], groups["附帶"], groups["未標"]) == (679, 286, 159)
            assert totals[140] - losses[301] - losses[303] - totals[120] == 185
        if floor > 120:
            print("追平第 120 關平均所需淨增勝場", totals[floor] - totals[120])
    assert totals == {120: 562, 130: 823, 140: 1124}


def collect(paths):
    # 僅保留原先已完成的分數。同一敵陣、卡序、銘文與樣本數，且已通過地牢合法性檢查。
    parse = runpy.run_path(str(HERE.parent / "dungeon-transfer-20261227/check.py"))["parse"]
    rows = []
    for path, (tag, _, digest) in zip(paths, CACHES, strict=True):
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("完整快照的雜湊不同")
        groups = defaultdict(dict)
        for i, sid, team, n, points in parse(json.loads(raw)):
            if i in shared:
                groups[i, team, n][sid] = points
        for (i, team, n), runs in groups.items():
            for a, b in combinations(sorted(runs), 2):
                if b >= 12:
                    deck = "、".join(f"{x}[{y}]" for x, y in team)
                    rows.append([tag, i, n, a, b, runs[a], runs[b], deck])
    return sorted(rows)


def gear_split(rows):
    # 每組以另存的 600 場版本為參照。只在 160 場之間比較分差。
    for enemy, pos, fixed, counts in [(308, 1, "周处[猬甲#]", (49, 7)), (316, 0, "吕绮玲[城卫]", (35, 12))]:
        subset = [r for r in rows if r[0] == "330-380" and r[1] == enemy]
        base, = [r[-1].split("、") for r in subset if r[2] == 600]
        assert base[pos] == fixed
        keep, change = [], []
        for _, _, n, _, _, a, b, deck in subset:
            if n != 160:
                continue
            team = deck.split("、")
            assert sum(x != y for x, y in zip(base, team, strict=True)) == 1
            (keep if team[pos] == fixed else change).append(b - a)
        assert (len(keep), len(change)) == counts
        for label, v in (("保留", keep), ("更換", change)):
            print(enemy, label, fixed, "後者較高、較低、平手", sum(x > 0 for x in v),
                  sum(x < 0 for x in v), v.count(0), "平均差", round(mean(v), 2))
        if enemy == 316:
            assert max(change) < 0 and sum(x > 0 for x in keep) == 30


def matched(paths=None):
    data = load(HERE / "pairs.json")
    assert data["snapshots"] == [list(x) for x in CACHES]
    if paths:
        assert collect(paths) == data["rows"]
    groups = defaultdict(list)
    seen = set()
    for tag, i, n, a, b, pa, pb, deck in data["rows"]:
        assert i in shared and 1 <= a < b <= 16 and b >= 12
        assert 0 <= pa <= 10000 and 0 <= pb <= 10000
        key = tag, i, n, a, b, deck
        assert key not in seen
        seen.add(key)
        groups[tag, i, n, a, b].append((pb - pa, re.sub(r"\[[^\]]*\]", "", deck)))
    for key, entries in sorted(groups.items()):
        diff, decks = zip(*entries)
        if key[2] == 160:
            assert len(set(decks)) == 1
        print(key, "牌序數", len(set(decks)), "後者較高、較低、平手", sum(x > 0 for x in diff), sum(x < 0 for x in diff),
              diff.count(0), "平均、中位", round(mean(diff), 1), median(diff))
    assert len(seen) == 159
    assert sum(len(entries) for key, entries in groups.items() if key[2] == 160) == 149
    assert len(groups["330-380", 308, 160, 12, 13]) == 56
    gear_split(data["rows"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="可選。12/25 設定目錄")
    parser.add_argument("--cache", nargs=2, type=Path, help="可選。兩份封存的地牢搜尋快照")
    args = parser.parse_args()
    resources()
    ceiling_signals(coverage(args.config))
    matched(args.cache)
