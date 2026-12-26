"""只讀核對。還原地牢題庫的固定選樣，並拆解既有戰績，不載入戰鬥引擎。"""
import hashlib
import itertools
import json
import random
import xml.etree.ElementTree as ET
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIG = ROOT / "evidence/client-resources/runtime-cache-google-20261031/assets/config"


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


def levels(name, digest):
    data = (CONFIG / (name + "Info.xml")).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    return {int(x.get("id")): x for x in ET.fromstring(data).iter("Level")
            if x.find("Battle") is not None}


def tree(x):
    return x.tag, tuple(sorted(x.attrib.items())), tuple(map(tree, x))


def core(x):
    return (x.get("StrategyID"), x.get("StrategyLevel"), x.get("AI"), tree(x.find("Battle")))


def compare():
    s = levels("Smash", "4c971f06d2642367c9948fe730dcabc7107b5680aff55fd3ccf5a51711f2067e")
    g = levels("Rog", "bfbf86cd58b47e36ff6f936ac63131895bcbb82470956f6e86db17b64924d231")
    a, b = ({k: core(v) for k, v in t.items()} for t in (s, g))
    pairs = [(i, j) for i in a for j in b if a[i] == b[j]]
    assert len(a.keys() & b.keys()) == 61 and sum(i == j for i, j in pairs) == 20
    assert [(i, j) for i, j in pairs if i != j] == [(115, 208)]
    for sec in load("site/data/levels-smash.json")["sections"]:
        if sec["start"] in (80, 150):
            pool = {int(x["id"]) for x in sec["lineups"]}
            print(sec["start"], "起", len(pool), "組中的對應", [(i, j) for i, j in pairs if i in pool])
    return g


def options(nodes, rng):
    if not nodes:
        return [(None, F(1))]
    rates = [int(x.get("rate")) for x in nodes]
    if rng is not None:
        return [(rng.choices(nodes, rates)[0], F(1))]
    return [(x, F(w, sum(rates))) for x, w in zip(nodes, rates)]


def distribution(node, rng=None):
    # 未指定畫面已見卡。重複卡名但星等、銘文不同時分開，完全相同才合併。
    result = Counter({(): F(1)})
    for card in node.find("Battle"):
        slot = Counter()
        for alt, p in options(card.findall("RandomCard"), rng):
            src = card if alt is None else alt
            for option, q in options(src.findall("Inscription"), rng):
                ins = (src.get("ins") or "0") if option is None else option.get("id")
                slot[int(src.get("id")), int(src.get("star")), int(ins)] += p * q
        result = Counter({prefix + (t,): w * v for prefix, w in result.items() for t, v in slot.items()})
    assert sum(result.values()) == 1
    return result


def audit(g):
    counts = {}
    for lid in range(300, 339):
        full = distribution(g[lid])
        panel = Counter()
        for v in range(8):
            draw = distribution(g[lid], random.Random(lid * 1000 + v))
            assert len(draw) == 1
            panel[next(iter(draw))] += 1
        assert panel.keys() <= full.keys()
        tv = sum(abs(p - F(panel[t], 8)) for t, p in full.items()) / 2
        counts[lid] = len(full), len(panel), tv
        if lid in (301, 303, 308, 309, 310):
            print(lid, "組合、涵蓋、總變異距離", len(full), len(panel), f"{float(tv):.2%}")
        if lid == 301:
            print("孫策、韓當", sorted(((t[5][2], t[6][2]), n) for t, n in panel.items()))
        if lid == 303:
            assert all(p == F(1, 16) for p in full.values())
            key = lambda t: (t[1][2], t[5][2], t[6][2], t[7][0])
            print("貂蟬、周瑜、孫策、末位", sorted((key(t), n) for t, n in panel.items()))
            assert sum(n for t, n in panel.items() if t[-1][0] == 157) == 7
    assert counts[301] == (4, 4, F(1, 8)) and counts[303] == (16, 6, F(5, 8))
    print("39 組中未涵蓋全部版本", sum(n > k for n, k, _ in counts.values()))
    print("總變異距離至少 1/2", [k for k, (_, _, tv) in counts.items() if tv >= F(1, 2)])


def old301():
    m = load("evidence/smash-20261220/multi.json")
    rows = {tuple(t): bits for _, _, t, bits, _ in m["validation"]["301"]}
    a, b = (rows[145, 191, 213, 220, 229, i, 206] for i in (111, 99))
    assert len(m["hidden301"]) == len(a) == len(b) == 768
    for key in sorted(set(map(tuple, m["hidden301"]))):
        ids = [j for j, p in enumerate(m["hidden301"]) if tuple(p) == key]
        z = Counter(a[j] + b[j] for j in ids)
        print("孫策、韓當", key, "場數、李儒勝、陳武勝、翻勝、轉敗", len(ids),
              z["11"] + z["10"], z["11"] + z["01"], z["01"], z["10"])


def candidates():
    data = load("evidence/roster-20261226/cards.json")
    roster = {int(c["instance"][4:]): c for c in data["cards"]}
    limit = data["limits"]["standard_deck_max_cost"]
    old = load("evidence/smash-retest-20261226/s2.json")
    teams = {int(k): [int(i[4:]) for i in old[k][0][0][0]] for k in ("301", "303")}
    assert limit == 166 and teams[301] == [145, 191, 213, 220, 229, 109, 321, 211]
    assert teams[303] == [206, 145, 229, 213, 220, 211, 298, 321]

    def show(name, ids):
        cards = [roster[k] for k in ids]
        cost = sum(c["cost"] for c in cards)
        assert len({c["card"]["id"] for c in cards}) == len(ids) <= 8 and cost <= limit
        print(name, cost, "、".join(c["tw"] + "[" + c["ins_tw"] + "]" for c in cards))

    for second, sixth in itertools.product((191, 256), (109, 142)):
        show("301", [145, second, 213, 220, 229, sixth, 321, 211])
    show("301 冥陣提前", [145, 191, 213, 220, 142, 229, 321, 211])
    show("301 同等待對照", [145, 191, 213, 220, 229, 52, 321, 211])
    base = [x for x in teams[303] if x != 213]
    show("303 七張", base)
    for h in (227, 256, 22, 52, 142):
        show("303 首位", [h] + base)
    show("303 只替換第四位", base[:3] + [227] + base[3:])
    show("303 關索原班換位", [206, 227, 145, 229, 220, 211, 298, 321])
    show("303 關索加廖化", [227, 206, 145, 229, 220, 211, 142, 321])


def records():
    data = json.loads((HERE / "excerpt.json").read_text(encoding="utf-8"))
    for lid, rows in data["openings"].items():
        print(lid, "候選、首位、次位", sum(x[-1] for x in rows),
              *(Counter(x[i] for x in rows for _ in range(x[-1])) for i in (0, 1)))
    assert data["openings"]["303"] == [["甘宁", "卑弥呼", "伏皇后", "鞠义", 12, 24]]
    next_plan = json.loads((HERE / "followup.json").read_text(encoding="utf-8"))
    later = next_plan["openings"]
    assert later["303"] == data["openings"]["303"]
    assert sum(x[-1] for x in later["301"] if x[1] == "诸葛果") == 21
    assert sum(x[-1] for x in later["301"]) == 27
    high = later["309"] + later["310"]
    assert all(x[0] == "周处" for x in high)
    assert sum(x[-1] for x in high if x[1] == "荀彧") == 54
    assert sum(x[-1] for x in high) == 59
    assert all(set(x[:2]) == {"周处", "吕绮玲"} for x in later["308"])
    z = [x for x in data["record"] if x["lid"] == 303]
    assert [x["stage"] for x in z] == [141, 184, 195, 196]
    assert all((x["deck"][0], x["ins"][0], x["win"]) == ("甘宁", "假死4", 1) for x in z)
    assert z[2]["deck"] == z[3]["deck"] and z[2]["ins"] == z[3]["ins"]


if __name__ == "__main__":
    audit(compare())
    old301()
    candidates()
    records()
