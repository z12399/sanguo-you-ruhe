"""把兩份地牢搜索快照整理為時間先後對照。只讀本機資料，未呼叫戰鬥引擎。"""
import argparse
import hashlib
import json
import runpy
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "dungeon-draft-20261227"
previous = runpy.run_path(str(PREV / "check.py"))
CC, IC = previous["costs"]()
unpack = previous["unpack"]
BEFORE = "171b9a48d66436112aae55be25de42a96a9a1df4dd253d14a40e031e7f82092c"
AFTER = "f9e1b73892389d09f3a5bf39a0a7b7c375e3296b8bf7ac358bd138deb5548066"
CAT = json.loads((ROOT / "site/data/catalog.json").read_text(encoding="utf-8-sig"))
CARDS = {c.get("s", c["n"]): c for c in CAT["cards"]}
GEAR = {i.get("s", i["n"]): i["n"] for i in CAT["ins"]}


def snapshot(path, sha):
    b = Path(path).read_bytes()
    if hashlib.sha256(b).hexdigest() != sha:
        raise ValueError(f"{path} 與凍結版本不同，請勿覆寫原資料")
    return json.loads(b)


def legal(team):
    return (len(team) == len({x for x, _ in team}) == 8
            and sum(CC[n] + IC[i] for n, i in team) <= 180
            and all(not i or GEAR[i.rstrip("12345")] not in CARDS[n]["no"] for n, i in team))


def parse(cache):
    for key, (p, count) in cache.items():
        lid, sid, line = key.split("|")
        roster = tuple(map(unpack, line.split("、")))
        if legal(roster):
            yield int(lid), int(sid), roster, count, round(p * 10000)


def menus(cache):
    out = defaultdict(dict)
    for lid, sid, team, count, p in parse(cache):
        if count != 160:
            continue
        names, gear = zip(*team)
        for idx, choice in enumerate(gear):
            context = gear[:idx] + (None,) + gear[idx + 1:]
            out[lid, sid, names, idx, context][choice] = p
    return {k: v for k, v in out.items() if len(v) >= 3}


def matched(early, new):
    groups = defaultdict(list)
    for (lid, sid, names, idx, base), old in menus(early).items():
        groups[lid, sid, names, idx].append((base, old))
    for (lid, sid, names, idx, now), later in menus(new).items():
        for base, old in groups[lid, sid, names, idx]:
            diffs = [j for j in range(8) if base[j] != now[j]]
            common = sorted(old.keys() & later.keys())
            if len(diffs) != 1 or len(common) < 3 or "" in common:
                continue
            j = diffs[0]
            yield dict(enemy=lid, sid=sid, cards=list(names), target=idx, before=list(base),
                       change=[j, now[j]], scores=[[k, old[k], later[k]] for k in common])


def priority(case):
    # 相同新配置不得複用。挑選只看配裝、團隊與可比較選項數，不看任何分數。
    return (-len(case["scores"]), case["enemy"], case["sid"], case["cards"], case["target"],
            [s or "" for s in case["before"]], case["change"], [x[0] for x in case["scores"]])


def keys(case, future):
    j, to = case["change"]
    for choice, old, new in case["scores"]:
        ins = case["before"].copy()
        if future:
            ins[j] = to
        ins[case["target"]] = choice
        t = tuple(zip(case["cards"], ins))
        assert legal(t)
        yield (case["enemy"], case["sid"], t), new if future else old


def unique_cases(all_cases):
    seen, out = set(), []
    for case in sorted(all_cases, key=priority):
        targets = {key for key, _ in keys(case, True)}
        if seen.isdisjoint(targets):
            seen.update(targets)
            out.append(case)
    return out


def compare301(cache):
    q, l = ("小乔", "城主"), ("廖化", "传送")
    data = defaultdict(dict)
    first303 = Counter()
    guan = Counter()
    liaos = Counter()
    for enemy, sid, team, count, p in parse(cache):
        if enemy == 301:
            for i, (name, ins) in enumerate(team, 1):
                if name == "廖化":
                    liaos[i, ins] += 1
            if team[0] in (q, l):
                data[sid, count, team[1:]][team[0]] = p
        if enemy == 303:
            first303[team[0]] += 1
            for i, (name, ins) in enumerate(team, 1):
                if name == "关索":
                    guan[i, ins] += 1
    paired = [(sid, count, tail, r[q], r[l]) for (sid, count, tail), r in data.items() if q in r and l in r]
    base, = [x for x in paired if x[1] == 600]
    rows = []
    for sid, n, t, sq, sl in paired:
        if n == 600:
            continue
        assert sid == base[0] and n == 160
        delta, = [i for i in range(7) if t[i] != base[2][i]]
        assert t[delta][0] == base[2][delta][0]
        rows.append([delta + 2, t[delta][1], sq, sl])
    assert len(rows) == 57

    def counts(c):
        return [[*item, n] for item, n in sorted(c.items())]

    return dict(first=[list(q), list(l)], sid=base[0], tail=[list(x) for x in base[2]],
                scores600=list(base[3:]), rows160=sorted(rows), liao301=counts(liaos),
                first303=counts(first303), guan303=counts(guan))


def build(first, second):
    a, b = snapshot(first, BEFORE), snapshot(second, AFTER)
    assert len(a) == 33440 and len(b) == 42832 and a.keys() <= b.keys()
    new = {k: v for k, v in b.items() if k not in a}
    updated = [k for k in a if a[k] != b[k]]
    assert all(b[k][1] > a[k][1] for k in updated)
    both = list(matched(a, new))
    cases = unique_cases(both)
    assert len(new) == 9392 and len(updated) == 119 and len(both) == 239 and len(cases) == 236
    return dict(source="Google Android 0.43.3 / 2026-12-25 config / 2026-12-27 Asia/Taipei / c07052d",
                before=["00:20:14", BEFORE, len(a)], after=["03:32:45", AFTER, len(b)],
                new=len(new), revised=len(updated), n=160, stages=[330, 380], scale=10000,
                matched=len(both), openings=compare301(b), cases=cases)


def validate(data):
    assert data["before"][1] == BEFORE and data["after"][1] == AFTER
    early, future = {}, {}
    for case in data["cases"]:
        i, new = case["change"]
        assert i != case["target"] and new != case["before"][i]
        assert case["before"][case["target"]] is None and len(case["before"]) == len(case["cards"]) == 8
        opts = case["scores"]
        assert len(opts) == len({x[0] for x in opts}) >= 3
        for key, value in keys(case, False):
            assert early.setdefault(key, value) == value and 0 <= value <= 10000
        for key, value in keys(case, True):
            assert key not in future and 0 <= value <= 10000
            future[key] = value
    assert early.keys().isdisjoint(future)
    assert len(future) == 1445 and len(data["cases"]) == 236
    assert len(set(x["enemy"] for x in data["cases"])) == 25
    print(f"共 {len(data['cases'])} 題。舊配置 {len(early)} 種，新配置 {len(future)} 種，前後無重疊。")
    op = data["openings"]
    assert len(op["rows160"]) == 57 and op["sid"] == 8
    for head in op["first"]:
        assert legal([head] + op["tail"])
        for pos, gear, _, _ in op["rows160"]:
            team = [head] + op["tail"]
            team[pos - 1] = [team[pos - 1][0], gear]
            assert legal(team)
    roster = json.loads((ROOT / "evidence/roster-20261226/cards.json").read_text(encoding="utf-8-sig"))
    cards = {int(x["instance"][4:]): x for x in roster["cards"]}
    lineup = json.loads((ROOT / "evidence/smash-retest-20261226/s2.json").read_text(encoding="utf-8-sig"))
    assert lineup["301"][0][0][0] == [f"card{k}" for k in [145, 191, 213, 220, 229, 109, 321, 211]]
    byname = {c["n"]: c for c in CAT["cards"]}
    for one in (211, 94, 254):
        for two in (191, 256):
            squad = [cards[k] for k in (one, two, 145, 213, 220, 229, 109, 321)]
            assert len({c["tw"] for c in squad}) == 8
            assert [byname[c["tw"]]["p"] for c in squad[:2]] == [2, 3]
            assert sum(c["cost"] for c in squad) == roster["limits"]["standard_deck_max_cost"] == 166
    print("301 地牢 57 對與基準統率合法。闖天關 6 隊均為現卡、統率 166、前兩位等待 2 和 3。")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", nargs=2, metavar=("BEFORE", "AFTER"))
    args = p.parse_args()
    frozen = json.loads((HERE / "transfer.json").read_text(encoding="utf-8"))
    validate(frozen)
    if args.cache:
        if build(*args.cache) != frozen:
            raise ValueError("完整快照與節錄不一致")
        print("已從兩份快取逐格、逐隊重建相符。")


if __name__ == "__main__":
    main()
