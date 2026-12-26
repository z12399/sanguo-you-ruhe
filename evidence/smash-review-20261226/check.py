"""重算已保存的敗場分布，核對當日持卡及候選陣容。無模擬器依賴。"""
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


roster = read("evidence/roster-20261226/cards.json")
cards = {x["instance"]: x for x in roster["cards"]}
limit = roster["limits"]["standard_deck_max_cost"]
catalog = read("site/data/catalog.json")
sections = read("site/data/levels-smash.json")["sections"]
pools = {s["start"]: {e["id"]: e for e in s["lineups"]} for s in sections}
base = read("evidence/smash-retest-20261226/site-teams.json")
teams = {x["id"]: x for x in base["teams"] if x["kind"] != "低關"}
comparison = read("evidence/smash-retest-20261226/s2.json")


def identity(c):
    return c["tw"], c["card"]["stars"], c["card"]["level"], c["ins_tw"]


def check(keys):
    assert 1 <= len(keys) <= 8
    assert len({cards[k]["card"]["id"] for k in keys}) == len(keys)
    cost = sum(cards[k]["cost"] for k in keys)
    assert cost <= limit
    return cost


def main():
    assert len(cards) == roster["count"] == 344 and limit == 166
    assert len(pools[80]) == 20 and len(pools[150]) == 26
    assert all(pools[80][k] == pools[150][k] for k in pools[80].keys() & pools[150].keys())
    print("150 起新增", sorted(pools[150].keys() - pools[80].keys()))
    index = {identity(x): key for key, x in cards.items()}
    site = read("site/data/smash-matchup.json")
    assert len(teams) == 25 and set(teams) == {g["id"] for g in site["groups"]}
    assert site["floors"] == base["floors"] and base["samples"] == 500
    slots = 0
    for g in site["groups"]:
        t = teams[g["id"]]
        m = g["main"]
        assert all(t[k] == m[k] for k in ("team", "gate", "rates"))
        assert m["strategy"] == catalog["strategies"][t["sid"] - 1]["n"]
        check([index[c["name"], c["star"], c["level"], c["ins"]] for c in t["team"]])
        slots += len(t["team"])
    print(len(teams), "隊", slots, "卡位")
    for i, floor in enumerate(base["floors"]):
        if not 80 <= floor < 150:
            continue
        loss = {k: base["samples"] - round(teams[k]["rates"][i] * base["samples"] / 100)
                for k in pools[80]}
        both = loss["301"] + loss["303"]
        print(floor, "301、303、總敗場、兩組占比", loss["301"], loss["303"],
              sum(loss.values()), f"{both / sum(loss.values()):.1%}")
    for ins in ("豪氣", "重生5"):
        print("于吉", ins, [k for k, t in teams.items() if any(
            c["name"] == "于吉" and c["ins"] == ins for c in t["team"])])
    assert comparison["307"][1][0][0] == comparison["300"][0][0][0]
    for (keys, sid, gate), rates in comparison["307"]:
        print("307", check(keys), catalog["strategies"][sid - 1]["n"], gate, rates)
    by_name = {x["n"]: x for x in catalog["cards"]}
    assert all((by_name[c["name"]]["g"], by_name[c["name"]]["c"]) == ("男", "吳")
               for c in pools[80]["301"]["cards"])
    candidates = {
        "301 原隊": [145, 191, 213, 220, 229, 109, 321, 211],
        "301 諸葛果": [145, 256, 213, 220, 229, 109, 321, 211],
        "301 袁術": [145, 191, 213, 220, 229, 109, 100, 211],
        "301 袁術提早": [145, 191, 213, 220, 100, 229, 109, 211],
        "301 雙層護牆": [145, 191, 213, 220, 111, 229, 39, 321],
        "303 原隊": [206, 145, 229, 213, 220, 211, 298, 321],
        "303 七張": [206, 145, 229, 220, 211, 298, 321],
        "303 李儒": [111, 206, 145, 229, 220, 211, 298, 321],
        "303 袁術": [100, 206, 145, 229, 220, 211, 298, 321],
        "300 七張": [206, 298, 224, 152, 229, 211, 39],
    }
    for tag, ids in candidates.items():
        keys = [f"card{k}" for k in ids]
        if tag.endswith("原隊"):
            assert keys == comparison[tag[:3]][0][0][0]
        print(tag, check(keys), "、".join(cards[k]["tw"] for k in keys))
    rune = {}
    for part in ("ta", "tb"):
        block = read(f"evidence/runes-20261225/{part}.json")
        for key in rune.keys() & block.keys():
            assert rune[key] == block[key]
        rune.update(block)
    allowed = pools[80].keys() & rune["無"].keys()
    assert len(allowed) == 17
    for key in ("無", "強軍", "堅甲", "滅吳"):
        print("12/25 同批第 149 關", key, f"{mean(rune[key][k] for k in allowed):.2f}")


if __name__ == "__main__":
    main()
