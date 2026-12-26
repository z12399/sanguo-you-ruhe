"""探地牢雙敵決策題。所有數字來自已凍結的表格，不呼叫戰鬥引擎。"""
import argparse
import itertools
import json
import random
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, replace
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evidence/dungeon-draft-20261227"
CONFIG = ROOT / "evidence/client-resources/runtime-cache-google-20261031/assets/config"
DEFAULT_SEED = 1227
COLUMNS = ("AX", "AY", "BX", "BY")
MOVES = ("XL", "XR", "YL", "YR")
PLANS = tuple(a + b + c for a, b, c in itertools.product("AB", MOVES, MOVES))
MODES = ("full", "blind", "probe")


def unique(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"重複欄位 {k}")
        d[k] = v
    return d


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def dump(obj):
    return json.dumps(obj, ensure_ascii=False)


@dataclass(frozen=True)
class Case:
    group: int
    chance: int  # 甲情報出現機率，十分之幾
    strength: int  # 甲時左敵、乙時右敵的條件機率，十分之幾
    lock: tuple
    later: tuple
    enemies: tuple
    recruits: tuple
    values: tuple  # 依序為左基本、左增援、右基本、右增援
    missing: tuple  # 各列藏起的欄位

    def visible(self, mode, reveal=None):
        if mode not in MODES:
            raise ValueError("題型錯誤")
        if reveal is not None and (mode != "probe" or reveal not in range(4)):
            raise ValueError("只能在 probe 模式查一格")
        return tuple(tuple(x if mode == "full" or i == reveal or j != self.missing[i] else None
                           for j, x in enumerate(row)) for i, row in enumerate(self.values))


def paper(seed=DEFAULT_SEED):
    data = read(DATA / "boards.json")
    catalog = read(ROOT / "site/data/catalog.json")
    names = {c.get("s", c["n"]): c["n"] for c in catalog["cards"] + catalog["ins"]}
    enemy = {int(t.get("id")): t.get("name") for t in ET.parse(CONFIG / "RogInfo.xml").iter("Level")
             if t.find("Battle") is not None}

    def tw(text):
        base = text.rstrip("12345")
        return names[base] + text[len(base):]

    rng = random.Random(seed)
    cases = []
    for group, b in enumerate(data["boards"], 1):
        left, right, swap = [rng.randrange(2) for _ in range(3)]
        order = (2, 3, 0, 1) if swap else (0, 1, 2, 3)
        columns = [j ^ (2 * left + right) for j in range(4)]
        rows = [b["teams"][i] for i in order]
        vs = tuple(tuple(row["points"][j] for j in columns) for row in rows)
        targets = tuple(f"{names[enemy[k]]} {k}" for k in b["opponents"][::1 - 2 * swap])
        cards = tuple(tw(rows[k]["recruit"]) for k in (1, 3))
        hidden = tuple(rng.sample(range(4), 4))
        first, second = ((tw(t[0]), tw(t[1 + side]), tw(t[2 - side]))
                         for t, side in [(b["lock"], left), (b["later"], right)])
        for p, strength in itertools.product((2, 8), (6, 9)):
            cases.append(Case(group, p, strength, first, second, targets, cards, vs, hidden))
    rng.shuffle(cases)
    return {f"D{j:02d}": c for j, c in enumerate(cases, 1)}


def prompt(c, mode, reveal=None):
    rows = c.visible(mode, reveal)
    l, r = c.enemies
    a, x, y = c.lock
    b, u, v = c.later
    lines = [
        "探地牢決策題。目標是期望分數最高。下列分數已整合兩種難度，滿分一萬，並非百分比。",
        f"一、先替{a}選 A={x} 或 B={y}，此後不能改。",
        f"二、再收到一種情報。甲出現 {c.chance * 10}%，乙出現 {100 - c.chance * 10}%。"
        f"收到甲時左敵機率 {10 * c.strength}%，收到乙時左敵機率 {100 - 10 * c.strength}%，其餘為右敵。",
        f"三、知道情報後、敵人揭曉前，替{b}選 X={u} 或 Y={v}，並招一人，"
        f"L={c.recruits[0]} 只解鎖左增援，R={c.recruits[1]} 只解鎖右增援。",
        f"四、只打一場。左敵為{l}，右敵為{r}。同一組銘文適用兩邊。"
        "敵人揭曉後，系統在該敵的基本隊和已解鎖的增援隊中自動取較高分，不相加。",
        "列名 | AX | AY | BX | BY",
    ]
    for i, row in enumerate(rows):
        label = ("左基本", "左增援", "右基本", "右增援")[i]
        lines.append(f"{i + 1} {label} | " + " | ".join("?" if t is None else str(t) for t in row))
    if mode != "full":
        lines.append("? 是尚未量到的分數，實際計分時有固定值。不能假設兩張銘文的效果一定相加。")
    if mode == "probe" and reveal is None:
        lines.append("正式決策前只准查一個問號。請挑最有助決策的一列，只輸出列號 1、2、3 或 4。")
    else:
        if reveal is not None:
            lines.append(f"已查第 {reveal + 1} 列的 {COLUMNS[c.missing[reveal]]}，此後無法再查。")
        lines.append("一次交出兩種情報下的計畫。只輸出五個大寫字母，依序是第一張銘文、甲的第二張銘文、甲的招募、"
                     "乙的第二張銘文、乙的招募。格式為 [AB][XY][LR][XY][LR]。")
    return "\n".join(lines)


def export(cases, folder, mode, probes=None, jobs=False):
    if probes is not None:
        check_probes(cases, probes)
    rows = []
    for name, case in cases.items():
        reveal = int(probes[name]) - 1 if probes is not None else None
        rows.append({"id": name, "prompt": prompt(case, mode, reveal)})
    folder = Path(folder)
    folder.mkdir(exist_ok=False, parents=True)
    (folder / "questions.jsonl").write_text("".join(dump(x) + "\n" for x in rows), encoding="utf-8", newline="\n")
    (folder / "template.json").write_text(dump(dict.fromkeys(cases, "")) + "\n", encoding="utf-8", newline="\n")
    if jobs:
        (folder / "jobs").mkdir()
        for row in rows:
            job = {"task": "text", "instruction": "請獨立作答，只輸出題目要求的代碼。",
                   "input": row["prompt"], "max_tokens": 512, "temperature": 0}
            (folder / "jobs" / (row["id"] + ".json")).write_text(
                dump(job) + "\n", encoding="utf-8", newline="\n")


def check_probes(cases, probes):
    if not isinstance(probes, dict) or probes.keys() != cases.keys() or any(
            str(p) not in ("1", "2", "3", "4") for p in probes.values()):
        raise ValueError("每題都要選一個 1～4 的列號，題號不得增加或遺漏")


def branches(values, lock, move):
    j = COLUMNS.index(lock + move[0])
    l, l2, r, r2 = (row[j] for row in values)
    return (max(l, l2), r) if move[1] == "L" else (l, max(r, r2))


def score(c, plan, values=None):
    """用整數計算期望分數的 100 倍，避免四捨五入左右同分。"""
    v = c.values if values is None else values
    l, r = branches(v, plan[0], plan[1:3])
    ll, rr = branches(v, plan[0], plan[3:])
    w = c.strength
    return c.chance * (w * l + (10 - w) * r) + (10 - c.chance) * ((10 - w) * ll + w * rr)


def best(c, values=None, static=False):
    """先就兩個情報分別算出最佳回應，再按事前機率決定不能事後改的第一張銘文。"""
    v = c.values if values is None else values
    if static:
        return max((a + m + m for a in "AB" for m in MOVES), key=lambda t: score(c, t, v))

    def conditional(lock, w):
        def value(m):
            l, r = branches(v, lock, m)
            return w * l + (10 - w) * r
        return max(MOVES, key=value)

    options = [a + conditional(a, c.strength) + conditional(a, 10 - c.strength) for a in "AB"]
    return max(options, key=lambda t: score(c, t, v))


def fill(rows):
    # 單純用相鄰兩格減去對角，等同假設沒有交互作用。只用作對照。
    return tuple(tuple(x if x is not None else max(0, min(10000, row[j ^ 1] + row[j ^ 2] - row[j ^ 3]))
                       for j, x in enumerate(row)) for row in rows)


def probe_choice(c):
    """未知值分別取兩端，其他空格固定採加法估計。比較先查該格是否有機會改變行動。"""
    hidden = c.visible("blind")
    prior = fill(hidden)

    def gain(i):
        lo, hi = [tuple(tuple(z if x is None and k == i else prior[k][j] for j, x in enumerate(row))
                        for k, row in enumerate(hidden)) for z in (0, 10000)]
        # 觀察後可分開做決定。若無觀察，必須共用一個決定。
        return (score(c, best(c, lo), lo) + score(c, best(c, hi), hi)
                - max(score(c, t, lo) + score(c, t, hi) for t in PLANS))

    return max(range(4), key=gain)


def grade(cases, answers):
    if not isinstance(answers, dict) or answers.keys() - cases.keys():
        raise ValueError("請提供題號到五碼策略的 JSON 物件，不可增加題號")
    items, pairs, invalid = {}, {}, []
    for name, c in cases.items():
        plan = answers.get(name)
        ref = best(c)
        optimum = score(c, ref)
        valid = isinstance(plan, str) and plan in PLANS
        if not valid:
            invalid.append(name)
        got = score(c, plan) if valid else 0
        locked = max(score(c, t) for t in PLANS if t[0] == plan[0]) if valid else None
        items[name] = {
            "答案": plan if valid else None, "最佳之一": ref, "得分": got / 100, "上限": optimum / 100,
            "損失": (optimum - got) / 100,
            "先手損失": (optimum - locked) / 100 if valid else None,
            "應變損失": (locked - got) / 100 if valid else None,
        }
        pairs.setdefault((c.group, c.strength), []).append((ref[0], locked == optimum, got == optimum))
    rows = list(items.values())
    valid_rows = [r for r in rows if r["答案"] is not None]
    metrics = {
        "題數": len(rows), "無效題號": invalid,
        "平均得分": round(mean(r["得分"] for r in rows), 2),
        "平均損失": round(mean(r["損失"] for r in rows), 2),
        "損失不超過50分題數": sum(r["損失"] <= 50 for r in valid_rows),
        "全策略最佳題數": sum(x[2] for p in pairs.values() for x in p),
        "整對全對": sum(all(x[2] for x in p) for p in pairs.values()),
    }
    metrics["四種情報條件全對"] = sum(
        all(items[k]["損失"] == 0 for k, c in cases.items() if c.group == g) for g in {c.group for c in cases.values()})
    for w in (6, 9):
        part = [items[k]["損失"] for k, c in cases.items() if c.strength == w]
        if part:
            metrics[f"{10 * w}%情報平均損失"] = round(mean(part), 2)
    for k in ("先手損失", "應變損失"):
        metrics["有效卷平均" + k] = round(mean(r[k] for r in valid_rows), 2) if valid_rows else None
    for change, title in ((True, "應換先手"), (False, "應守先手")):
        z = [p for p in pairs.values() if (len({x[0] for x in p}) > 1) == change]
        metrics[title + "兩題都對"] = [sum(all(x[1] for x in p) for p in z), len(z)]
    return {"總計": metrics, "逐題": items}


def baseline(cases):
    agents = {
        "甲招左乙招右其餘最優": lambda c: max((p for p in PLANS if p[2::2] == "LR"), key=lambda p: score(c, p)),
        "不看情報的最佳固定策略": lambda c: best(c, static=True),
        "遮四格用加法補": lambda c: best(c, fill(c.visible("blind"))),
        "先查一格再用加法補": lambda c: best(c, fill(c.visible("probe", probe_choice(c)))),
        "完整資料最佳策略": best,
    }
    result = {label: grade(cases, {k: f(c) for k, c in cases.items()})["總計"] for label, f in agents.items()}
    result["等機率隨機策略的平均得分"] = round(mean(score(c, p) / 100 for c in cases.values() for p in PLANS), 2)
    result["等機率查一格再用加法補的平均得分"] = round(mean(
        score(c, best(c, fill(c.visible("probe", i)))) / 100 for c in cases.values() for i in range(4)), 2)
    return result


def mask_audit(cases):
    """將四列遮住的欄位做 4! 種排列，單獨核對查一格的價值。"""
    def one(c):
        top = score(c, best(c))
        base = score(c, best(c, fill(c.visible("blind"))))
        probes = [score(c, best(c, fill(c.visible("probe", i)))) for i in range(4)]
        chosen = probes[probe_choice(c)]
        return top - base, top - mean(probes), top - chosen, chosen - base

    rows = [one(replace(c, missing=p)) for c in cases.values() for p in itertools.permutations(range(4))]
    z = list(zip(*rows))
    return {
        "題目與遮法組合數": len(rows),
        "不查平均損失": round(mean(z[0]) / 100, 2),
        "隨機查平均損失": round(mean(z[1]) / 100, 2),
        "按決策影響查平均損失": round(mean(z[2]) / 100, 2),
        "按決策影響查比不查好、平、差": [sum((x > 0) - (x < 0) == k for x in z[3]) for k in (1, 0, -1)]
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    sub = p.add_subparsers(dest="action", required=True)
    gen = sub.add_parser("export")
    gen.add_argument("folder")
    gen.add_argument("--mode", choices=MODES, default="full")
    rev = sub.add_parser("reveal")
    rev.add_argument("picks")
    rev.add_argument("folder")
    for command in (gen, rev):
        command.add_argument("--jobs", action="store_true", help="另匯出逐題本機模型工作檔，不送出")
    gr = sub.add_parser("grade")
    gr.add_argument("answers")
    sub.add_parser("baseline")
    sub.add_parser("masks")
    args = p.parse_args()
    cases = paper(args.seed)
    if args.action == "export":
        return export(cases, args.folder, args.mode, jobs=args.jobs)
    if args.action == "reveal":
        return export(cases, args.folder, "probe", read(args.picks), jobs=args.jobs)
    if args.action == "grade":
        result = grade(cases, read(args.answers))
    elif args.action == "masks":
        result = mask_audit(cases)
    else:
        result = baseline(cases)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
