"""讀舊資料核對闖天關保牆與修葺的數字。沒有匯入戰鬥程式。"""
import ast
import json
import re
from collections import Counter, namedtuple
from itertools import combinations
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Frame = namedtuple("Frame", "wall field hand enemies")


def text(file):
    return (ROOT / file).read_text(encoding="utf-8-sig")


def read(file):
    return json.loads(text(file))


def traces():
    losses = {}
    for offset in (0, 10, 20, 30):
        lines = text(HERE / f"w_{offset}.txt").splitlines()
        seen = 0
        for line in lines:
            if line.startswith("== 敗 "):
                seed = int(line.split()[-1])
                assert seed not in losses and 995000000 + offset <= seed < 995000010 + offset
                losses[seed] = []
                seen += 1
            elif line.startswith("R"):
                turn, wall, enemy, field, hand, enemies = re.fullmatch(
                    r"R(\d+) 牆(\d+) 敵牆(\d+)｜我 (.*?)｜手 (.*?)｜敵(.*)", line
                ).groups()
                assert int(turn) == len(losses[seed]) + 1
                if turn == "1":
                    assert int(enemy) == 384000
                losses[seed].append(Frame(int(wall), field, hand.split(), enemies))
            else:
                assert line == f"敗 {seen} []"
    assert len(losses) == 11
    hp = 45000
    gaps = []
    for turns in losses.values():
        assert all(f.wall == hp and not f.enemies.strip() for f in turns[:3])
        assert turns[3].field == "" and "董袭" not in turns[4].field and "董袭" in turns[4].hand
        gaps.append(hp - turns[3].wall)
    ends = Counter(len(t) for t in losses.values() if t[-1].wall == 0)
    assert ends == {5: 1, 7: 7, 8: 2}
    assert [(t[-1].wall, t[-1].field) for t in losses.values() if t[-1].wall] == [(122, "")]
    assert median(gaps) == 27557
    print("303 舊敗局", len(gaps), "牆歸零的末回合", dict(ends), "第 4 回合末缺口中位數", median(gaps))
    windows(losses.values())
    return gaps


def windows(losses):
    seen = Counter()
    for t in losses:
        enemy = [(n, int(a)) for n, a in re.findall(r"([^ 0-9]+)(\d+)/", t[3].enemies)]
        assert len(enemy) == 4 and {"吕布", "甄姬"} <= dict(enemy).keys()
        assert dict(enemy)["吕布"] > max(a for n, a in enemy if n != "吕布")
        for turn, f in enumerate(t[:8], 1):
            if "陈武" in f.hand or "陈武" in f.field:
                seen[turn] += 1
        if len(t) >= 8:
            assert "陈武" in t[7].hand
    assert sum("魔*吕布" in t[3].enemies for t in losses) == 10
    net = [t[5].wall - t[4].wall for t in losses if len(t) >= 6]
    assert (len(net), min(net), median(net), max(net)) == (10, 939, 4256, 5125)
    assert seen == {8: 3} and sum(len(t) >= 8 for t in losses) == 3
    print("第 5 到第 6 回合末牆淨變化", sorted(net), "中位數", median(net))
    print("前 8 回合，陳武在手上或場上的快照數", dict(seen))


def timing():
    # s2.py 的勝率是 round(勝場 / 4, 1)。400 場的每個可能輸出都唯一。
    wins = {round(n / 4, 1): n for n in range(401)}
    assert len(wins) == 401
    results = read("evidence/smash-retest-20261226/s2.json")
    old = read("evidence/smash-weak-20261224/result.json")
    base = old["groups"]["303"]
    (a, ra), (b, rb), (c, rc) = results["303"]
    assert a == [base["team"], base["sid"], base["gate"]]
    assert a[0] == b[0] and a[1:] == [5, 5] and b[1:] == [5, 3]
    assert c == [a[0][:6] + a[0][6:][::-1], 5, 5]
    cards = {x["instance"]: x for x in read("evidence/roster-20261226/cards.json")["cards"]}
    for key in a[0]:
        assert (cards[key]["tw"], cards[key]["ins_tw"]) == (old["cards"][key]["name"], old["cards"][key]["ins"])
    assert [cards[k]["tw"] for k in a[0][4:]] == ["董襲", "甄姬", "沙摩柯", "陳武"]
    assert cards[a[0][-1]]["ins_tw"] == "城主"

    def delta(x, y):
        assert len(x) == len(y) == 8
        return [wins[i] - wins[j] for i, j in zip(x, y)]

    assert delta(rb, ra) == [-17, -4, -13, -15, -18, -14, -15, -24]
    assert delta(rc, ra) == [-4, 4, -1, 3, -4, 2, 3, 1]
    print("303 陳武第 7 格減第 8 格，勝場差", delta(rc, ra))
    pairs = {}
    for group, rows in results.items():
        for ((team, sid, start), x), ((other, skill, alt), y) in combinations(rows, 2):
            if (team, sid) != (other, skill) or start == alt:
                continue
            assert group not in pairs
            pairs[group] = (sid, start, alt, delta(x, y))
            print("同隊只改首放，敵陣、兵法、兩時點、勝場差", group, *pairs[group])
    assert set(pairs) == {"200", "300", "301", "303", "307"}


def cost(gaps):
    items = read("evidence/roster-20261225/items.json")
    repair, = [x for x in items["strategies"] if x["name"] == "修葺"]
    skill = read("site/data/catalog.json")["strategies"][11]
    assert skill["n"] == "修葺" and skill["lv"] == repair["level"] == 5
    assert repair["currency"] == "水晶" and repair["to_60"] == 622000
    assert "水晶 10,635" in text("docs/owned-now.md")
    paid = {lv: sum(items["strategy_cost_by_level"][str(n)] for n in range(6, lv + 1)) for lv in range(5, 61)}
    assert paid[60] == 622000 and max(k for k, v in paid.items() if v <= 10635) == 9
    print("等級、從 5 級累計水晶、面板、舊缺口可容納均值、可吃滿單次補量的場數")
    for lv in (5, 9, 20, 30, 40, 50, 58, 60):
        v = skill["v"][lv - 1]
        print(lv, paid[lv], v, round(mean(min(x, v) for x in gaps)), sum(x >= v for x in gaps))
    assert skill["v"][-1] == 24000


def teams():
    tree = ast.parse(text("tools/phone-native/smash_matchup.py"))
    ids, = [ast.literal_eval(t.value) for t in tree.body if isinstance(t, ast.Assign)
            and any(isinstance(k, ast.Name) and k.id == "SIDS" for k in t.targets)]
    assert ids == list(range(1, 12)) and "for x in M.SIDS" in text("evidence/smash-retest-20261226/s2.py")
    pool, = [s for s in read("site/data/levels-smash.json")["sections"] if s["start"] == 80]
    valid = {x["id"] for x in pool["lineups"]}
    data = read("evidence/smash-retest-20261226/site-teams.json")
    chosen = [x for x in data["teams"] if x["id"] in valid and x["kind"] != "低關"]
    assert len(chosen) == len({x["id"] for x in chosen}) == len(valid) == 20
    pos = {x["id"]: j for x in chosen for j, c in enumerate(x["team"], 1) if c["name"] == "董襲"}
    assert Counter(pos.values()) == {4: 6, 5: 3}
    assert all(c["star"] == 5 and c["ins"] == "神速" for x in chosen for c in x["team"] if c["name"] == "董襲")
    losses = {x["id"]: data["samples"] - round(data["samples"] * x["rates"][data["floors"].index(120)] / 100)
              for x in chosen}
    assert (sum(losses.values()), sum(losses[k] for k in pos), losses["301"] + losses["303"]) == (562, 394, 286)
    print("第 120 關 20 組中董襲位置", pos, "總敗場、301、303", sum(losses.values()), losses["301"], losses["303"])
    runes = read("evidence/runes-20261225/ta.json")
    for name in ("無", "強軍", "堅甲", "滅吳"):
        v = runes[name]
        assert len(v.keys() & valid) == 17
        print("童淵符文", name, "第 149 關 17 組平均、301、303",
              round(mean(v[i] for i in v.keys() & valid), 2), v["301"], v["303"])


def dungeon():
    data = read(HERE / "dungeon.json")
    plan = data["planned"]
    assert len(plan) == 39 and Counter(plan.values())[12] == 14 and (plan["301"], plan["303"]) == (8, 12)
    entries = data["attempts"]
    assert len(entries) == 117 and {x[0] for x in entries} == set(range(150, 266))
    repairs = [r for r in entries if r[2] == 12]
    assert len(repairs) == 27 and all("修葺" in r[3] for r in repairs)
    strong = [r for r in repairs if "兵法不用修葺" in r[3]]
    assert len(strong) == 5 and {x[1] for x in strong} == {322}
    assert sum("差不多" in x[3] for x in repairs) == 22
    print("地牢修葺選用次數", len(repairs), "解說中領先所比較替代兵法至少 3 個百分點的關卡", [r[0] for r in strong])


if __name__ == "__main__":
    cost(traces())
    timing()
    teams()
    dungeon()
