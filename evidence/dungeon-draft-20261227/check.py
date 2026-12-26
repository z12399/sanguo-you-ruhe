"""核對雙敵試題的來源、配裝和隊伍限制。傳入原快照時逐格核對快取值。"""
import argparse
import hashlib
import itertools
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIG = ROOT / "evidence/client-resources/runtime-cache-google-20261031/assets/config"


def costs():
    # 沿用 rogsim.py 的查表次序。同名卡可能有不同編號與統率，先限定地牢卡池。
    cards = {int(t.get("ID")): t for t in ET.parse(CONFIG / "CardBaseInfo.xml").iter("Card")}
    pool = {int(c.get("id")) for s in ET.parse(CONFIG / "CardPool.xml").getroot().findall("Rog") for c in s}
    cc, skill, ic = {}, {}, {"": 0}
    for i in sorted(pool):
        cc.setdefault(cards[i].get("Name"), int(cards[i].get("cost")))
    for s in ET.parse(CONFIG / "CardSkill.xml").iter("Skill"):
        skill.setdefault(int(s.get("ID")), s.get("Name"))
    extra = {1: 0, 2: 0, 3: 1, 4: 1, 5: 2, 6: 2, 7: 3, 8: 3}
    for r in ET.parse(CONFIG / "Inscription.xml").getroot().find("InscriptionList"):
        i = int(r.get("id"))
        tier = int(r.get("rare"))
        if i and i in skill and tier in extra:
            ic.setdefault(skill[i], extra[tier])
    return cc, ic


def unpack(slot):
    match = re.fullmatch(r"([^\[\]]+)(?:\[([^\[\]]*)\])?", slot)
    assert match, slot
    return match.groups()


def validate(path=None):
    data = json.loads((HERE / "boards.json").read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / "site/data/catalog.json").read_text(encoding="utf-8-sig"))
    cards = {x.get("s", x["n"]): x for x in catalog["cards"]}
    ins = {x.get("s", x["n"]): x["n"] for x in catalog["ins"]}
    exp = ROOT / "evidence/client-resources/game-google-0.43.3/assets/config/ExpConfig.xml"
    assert max(int(x.get("cost")) for x in ET.parse(exp).iter() if x.get("cost")) == data["cap"] == 180
    cc, ic = costs()
    cache = None
    if path:
        raw = Path(path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != data["sha256"]:
            raise ValueError("快取版本不同，不可混用")
        cache = json.loads(raw)
        assert len(cache) == 33440
        totals = Counter(sum(cc[n] + ic[i] for n, i in map(unpack, k.split("|")[2].split("、"))) for k in cache)
        excess = {v: n for v, n in totals.items() if v > data["cap"]}
        assert excess == {181: 143, 182: 5, 183: 1}
        print("原始快取超額分布", excess)
    scores = {}
    limits = []
    for idx, b in enumerate(data["boards"] + [data["example"]]):
        sample = idx == len(data["boards"])
        assert len(b["teams"]) == (1 if sample else 4)
        assert len(set(b["opponents"])) == (1 if sample else 2)
        x, y = b["lock"][0], b["later"][0]
        assert x != y and all(len(set(t[1:])) == 2 for t in (b["lock"], b["later"]))
        fixed = {}
        used = defaultdict(list)
        for j, row in enumerate(b["teams"]):
            assert 1 <= row["sid"] <= len(catalog["strategies"])
            slots = [unpack(s) for s in row["cards"]]
            assert len({n for n, _ in slots}) == len(slots) == 8
            assert {n for n, i in slots if i is None} == {x, y}
            for n, i in slots:
                assert fixed.setdefault(n, i) == i
                used[n].append(j)
                assert cards[n]["cost"] == cc[n]
            assert len(row["points"]) == 4
            for m, (u, v) in enumerate(itertools.product(b["lock"][1:], b["later"][1:])):
                gear = {**fixed, x: u, y: v}
                score = row["points"][m]
                assert type(score) is int and 0 <= score <= data["scale"]
                cost = sum(cc[n] + ic[gear[n]] for n, _ in slots)
                assert cost <= data["cap"]
                limits.append(cost)
                for n, _ in slots:
                    if gear[n]:
                        assert ins[gear[n].rstrip("12345")] not in cards[n]["no"]
                label = "、".join(f"{n}[{gear[n]}]" for n, _ in slots)
                key = f"{b['opponents'][j // 2]}|{row['sid']}|{label}"
                assert scores.setdefault(key, score) == score
                if cache is not None:
                    p, n = cache[key]
                    assert abs(data["scale"] * p - score) < 1e-6 and n == 2 * data["n_each"] == 160
        if not sample:
            for j in (1, 3):
                assert used[b["teams"][j]["recruit"]] == [j]
            assert all("recruit" not in b["teams"][j] for j in (0, 2))
        else:
            assert len(scores) == 188 + 4 and len(limits) == 192 + 4
    print("題庫 192 格、188 個相異鍵，另有 4 格教學例，統率範圍", min(limits), max(limits))
    print("完整快照核對通過" if cache is not None else "已驗證內部一致性，未指定完整快照")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache")
    validate(parser.parse_args().cache)
