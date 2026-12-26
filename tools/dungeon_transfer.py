"""探地牢換裝題。只把舊分數交給模型，交卷後以另一時點首次出現的配置評分。"""
import argparse
import hashlib
import itertools
import json
import random
import re
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from statistics import mean
from string import ascii_uppercase
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evidence/dungeon-transfer-20261227/transfer.json"
CFG = ROOT / "evidence/client-resources/runtime-cache-google-20261031/assets/config"
PRACTICE = {301, 308, 330, 335}
SEED = 1227
PARTS = ("practice", "test", "short", "all")
NO_ANSWERS = object()


def unique(fields):
    result = {}
    for k, v in fields:
        if k in result:
            raise ValueError(f"重複題號或欄位 {k}")
        result[k] = v
    return result


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def dump(x):
    return json.dumps(x, ensure_ascii=False)


@lru_cache(maxsize=1)
def catalog():
    d = read(ROOT / "site/data/catalog.json")
    cards, gear = ({x.get("s", x["n"]): x for x in d[field]} for field in ("cards", "ins"))
    enemies = {int(x.get("id")): cards[x.get("name")]["n"]
               for x in ET.parse(CFG / "RogInfo.xml").iter("Level")
               if x.find("Battle") is not None and int(x.get("id")) >= 300}
    return cards, gear, d["strategies"], enemies


def at_level(text, lv):
    if isinstance(text, list):
        return text[lv - 1]
    return re.sub(r"{([^{}]+)}", lambda m: m[1].split("|")[lv - 1], text)


def inscription(name):
    if not name:
        return "無", "沒有銘文"
    base = name.rstrip("12345")
    suffix = name[len(base):]
    item = catalog()[1][base]
    return item["n"] + suffix, at_level(item["t"], int(suffix or 1))


def visible(case):
    """出題、分組、選項順序一律只取舊資料。"""
    return {**case, "scores": [[k, old] for k, old, _ in case["scores"]]}


def identity(row):
    return hashlib.sha256(dump(visible(row)).encode()).hexdigest()


def cases(part="test", seed=SEED, data=None, *, budget=False):
    if part not in PARTS:
        raise ValueError("卷別錯誤")
    rows = (read(DATA) if data is None else data)["cases"]
    if part != "all":
        rows = [r for r in rows if (r["enemy"] in PRACTICE) == (part == "practice")]
    rows = sorted(rows, key=identity)
    if part == "short":
        first = {}
        for c in rows:
            first.setdefault(c["enemy"], c)
        rows = list(first.values())
    out = {}
    for c in rows:
        uid = identity(c)
        opts = list(c["scores"])
        random.Random(f"{seed}-{uid}").shuffle(opts)
        tag = f"{'B' if budget else 'T'}{seed}-{uid[:8]}"
        if tag in out:
            raise ValueError("題號重複")
        out[tag] = {**c, "scores": opts}
    return out


def prompt(row, mode="skills", *, budget=False):
    if mode not in ("skills", "names", "numbers"):
        raise ValueError("題文類型錯誤")
    skills = mode == "skills"
    cards, _, strategies, enemies = catalog()
    target = row["target"]
    j, to = row["change"]
    old = row["before"][j]

    def name(i):
        return cards[row["cards"][i]]["n"]

    team = "、".join(name(i) + "[" + ("待選" if i == target else inscription(g)[0]) + "]"
                   for i, g in enumerate(row["before"]))
    goal = f"觀察第{target + 1}位{name(target)}的銘文" if budget else f"為第{target + 1}位{name(target)}選銘文"
    text = [
        f"探地牢。對手{enemies[row['enemy']]} {row['enemy']}，我方兵法{strategies[row['sid'] - 1]['n']}。"
        "我方滿星，原牌序如下。",
        team,
        f"現在只把第{j + 1}位{name(j)}的{inscription(old)[0]}換成{inscription(to)[0]}，"
        f"{goal}。其他條件固定。",
        "分數是隊友換裝前的整隊表現，愈高愈好，滿分一萬。"
        "換裝後的分數未知，選項均合法。",
    ]
    if mode == "numbers":
        goal = "觀察另一名武將的銘文" if budget else "為另一名武將選銘文"
        text = [f"探地牢。我方只有一名隊友換了銘文。{goal}，其他條件固定。", text[-1]]
    if skills:
        card = cards[row["cards"][target]]
        text += [f"隊友原效果為{inscription(old)[1]}。現在為{inscription(to)[1]}。",
                 name(target) + "的技能如下。"]
        text.extend(f"{s['n']}　{at_level(s['t'], card['m'])}" for s in card["sk"])
    for letter, (raw, pts) in zip(ascii_uppercase, row["scores"]):
        label, desc = inscription(raw)
        if mode == "numbers":
            text.append(f"{letter}　{pts}")
        else:
            text.append(f"{letter}　{label}　{pts}" + ("　" + desc if skills else ""))
    if budget:
        text.append("每題一定驗證舊分第一名。全卷有四分之一的題目（向下取整）可加驗舊分第二名，"
                    "加驗時保留兩者新分較高的結果。舊分同名次隨機打散。"
                    "在看到任何新分前，估計本題加驗平均能多拿幾分。"
                    "將依預估增益由高至低分配名額。只輸出一個 0 到 10000 的整數。")
    else:
        text.append("預先選首選和備選，只輸出兩個不同的大寫字母，無空格。"
                    "分別計首選新分及兩者新分的最高分。")
    return "\n".join(text)


def export(z, folder, mode="skills", jobs=False, *, budget=False):
    rows = [{"id": k, "prompt": prompt(visible(v), mode, budget=budget)} for k, v in z.items()]
    dst = Path(folder)
    dst.mkdir(parents=True, exist_ok=False)
    (dst / "questions.jsonl").write_text("".join(dump(x) + "\n" for x in rows), encoding="utf-8", newline="\n")
    (dst / "template.json").write_text(dump(dict.fromkeys(z, "")) + "\n", encoding="utf-8", newline="\n")
    if jobs:
        (dst / "jobs").mkdir()
        instruction = "請只輸出一個 0 到 10000 的整數。" if budget else "請只輸出兩個不同的選項字母。"
        for row in rows:
            task = {"task": "text", "instruction": instruction,
                    "input": row["prompt"], "max_tokens": 512, "temperature": 0}
            (dst / "jobs" / (row["id"] + ".json")).write_text(
                dump(task) + "\n", encoding="utf-8", newline="\n")


def loss(row, picks):
    """以本題最佳分為零損失。第二個選項不取代首選，只擴充可驗證的集合。"""
    scores = [s[2] for s in row["scores"]]
    top = max(scores)
    return top - scores[picks[0]], top - max(scores[i] for i in picks)


def old_choices(row):
    """不偏好字母序。第一名並列時等機率取兩個，第二名並列時等機率選備選。"""
    pts = [pick[1] for pick in row["scores"]]
    order = sorted(pts, reverse=True)
    one = [i for i, x in enumerate(pts) if x == order[0]]
    two = [i for i, x in enumerate(pts) if x == order[1]]
    return [(i, j) for i in one for j in two if i != j]


def expected(row, old):
    pairs = old_choices(visible(row)) if old else itertools.permutations(range(len(row["scores"])), 2)
    return tuple(map(mean, zip(*(loss(row, picks) for picks in pairs))))


def summary(rows):
    by_enemy = defaultdict(list)
    for enemy, a, b in rows:
        by_enemy[enemy].append((a, b))

    def means(items):
        return [round(mean(col), 2) for col in zip(*items)]

    direct = [(a, b) for _, a, b in rows]
    macro = [list(map(mean, zip(*items))) for items in by_enemy.values()]
    return {"題數": len(rows), "敵陣數": len(by_enemy), "逐題平均損失": means(direct),
            "各敵陣等權平均損失": means(macro)}


def informative(r):
    return len({v[2] for v in r["scores"]}) > 1


def signal_summary(z, rows):
    # 作答後才區分。不能把同分題的資訊流到題面，或讓大量同分題灌高正確率。
    informative_rows = [v for r, v in zip(z.values(), rows) if informative(r)]
    return summary(informative_rows) if informative_rows else None


def baseline(z):
    rows = list(z.values())
    out = {}
    for label, old in [("均勻隨機", False), ("舊分前二", True)]:
        scores = [(r["enemy"], *expected(r, old)) for r in rows]
        out[label] = summary(scores)
        out[label]["只計選項有分差的題目"] = signal_summary(z, scores)
    out["比較數量"] = [len(rows), len(rows) * 2, sum(len(r["scores"]) for r in rows)]
    return out


def grade(z, answers):
    if not isinstance(answers, dict) or answers.keys() - z.keys():
        raise ValueError("答卷須為本卷的題號對應字母，不得增加題號")
    rows, bad, details = [], [], {}
    for k, r in z.items():
        codes = ascii_uppercase[:len(r["scores"])]
        ans = answers.get(k)
        if isinstance(ans, str):
            ans = ans.strip()
        if isinstance(ans, str) and len(ans) == 2 and ans[0] != ans[1] and all(x in codes for x in ans):
            a, b = loss(r, [codes.index(x) for x in ans])
        else:
            bad.append(k)
            a = b = max(s[2] for s in r["scores"])
        rows.append((r["enemy"], a, b))
        details[k] = [a, b]
    total = summary(rows)
    total["只計選項有分差的題目"] = signal_summary(z, rows)
    invalid = set(bad)
    valid = [v for k, v in details.items() if k not in invalid]
    kept = [v for k, v in details.items() if k not in invalid and informative(z[k])]
    total["有分差且有效的題數"] = len(kept)
    total["有分差且有效的精確最佳題數"] = [sum(v[i] == 0 for v in kept) for i in (0, 1)]
    total["有效答卷損失超過500題數"] = [sum(v[i] > 500 for v in valid) for i in (0, 1)]
    ref = baseline(z)["舊分前二"]["各敵陣等權平均損失"]
    total["比舊分前二省下的損失"] = [round(x - y, 2) for x, y in zip(ref, total["各敵陣等權平均損失"])]
    return {"總計": total, "無效題號": bad, "逐題損失": details}


def slots(priorities, n):
    """恰用 n 個名額，門檻上同分的題目等機率入選。"""
    if not 0 <= n <= len(priorities):
        raise ValueError("額外驗證次數超出範圍")
    if not n:
        return [0] * len(priorities)
    order = sorted(priorities, reverse=True)
    limit = order[n - 1]
    share = Fraction(n - order.index(limit), order.count(limit))
    return [share if x == limit else int(x > limit) for x in priorities]


def budget_rows(z):
    """先算舊排序的兩種損失，精確平均並列，避免分數捨入影響預算分配。"""
    rows = []
    for r in z.values():
        public = visible(r)
        first, second = sorted((x[1] for x in public["scores"]), reverse=True)[:2]
        choices = old_choices(public)
        a, b = (Fraction(sum(col), len(col)) for col in zip(*(loss(r, q) for q in choices)))
        rows.append((r["enemy"], a, a - b, first, first - second))
    return rows


def allocate(rows, priorities, n):
    if len(rows) != len(priorities):
        raise ValueError("每題須有一個優先值")
    take = slots(priorities, n)
    by_enemy = defaultdict(list)
    for (enemy, base, gain, _, _), prob in zip(rows, take):
        by_enemy[enemy].append(base - prob * gain)
    return mean(x for group in by_enemy.values() for x in group), mean(mean(g) for g in by_enemy.values())


def budget_study(z, answers=NO_ANSWERS):
    """固定加驗次數。事後上限只用來估算還有多少可改進空間。"""
    rows = budget_rows(z)
    n = len(rows) // 4
    low, close = [-v[3] for v in rows], [-v[4] for v in rows]
    equal, hindsight = [0] * len(rows), [v[2] for v in rows]
    out = {"題數": len(rows), "可加驗題數": n, "總驗證次數": len(rows) + n}

    def report(priority, size=n):
        direct, macro = allocate(rows, priority, size)
        return {"逐題平均損失": round(float(direct), 2), "各敵陣等權平均損失": round(float(macro), 2)}

    out["不加驗"] = report(equal, 0)
    out["隨機加驗"] = report(equal)
    out["舊前二分差小優先"] = report(close)
    out["舊最高分低優先"] = report(low)
    out["事後依增益分配"] = report(hindsight)
    out["全部加驗"] = report(equal, len(rows))
    if answers is not NO_ANSWERS:
        if not isinstance(answers, dict) or answers.keys() - z.keys():
            raise ValueError("答卷應為本卷題號對應預估增益，不得增加題號")
        priorities, bad = [], []
        for k in z:
            raw = answers.get(k)
            if type(raw) is int:
                raw = str(raw)
            if isinstance(raw, str) and re.fullmatch(r"[0-9]{1,5}", raw.strip()) and int(raw) <= 10000:
                priorities.append(int(raw.strip()))
            else:
                bad.append(k)
                priorities.append(0)
        out["無效題號"] = bad
        out["有效題數"] = len(rows) - len(bad)
        out["交卷分配"] = report(priorities)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--part", choices=PARTS, default="test")
    p.add_argument("--seed", type=int, default=SEED)
    p.add_argument("--budget", action="store_true", help="固定驗證舊第一，只預估加驗第二名的增益")
    sub = p.add_subparsers(dest="cmd", required=True)
    create = sub.add_parser("export")
    create.add_argument("folder")
    create.add_argument("--mode", choices=("skills", "names", "numbers"), default="skills")
    create.add_argument("--jobs", action="store_true", help="另匯出逐題文字工作檔，不送出")
    sub.add_parser("baseline")
    sub.add_parser("grade").add_argument("answers")
    args = p.parse_args()
    z = cases(args.part, args.seed, budget=args.budget)
    if args.cmd == "export":
        export(z, args.folder, args.mode, args.jobs, budget=args.budget)
    else:
        if args.budget:
            result = budget_study(z) if args.cmd == "baseline" else budget_study(z, read(args.answers))
        else:
            result = baseline(z) if args.cmd == "baseline" else grade(z, read(args.answers))
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as err:
        raise SystemExit(str(err))
