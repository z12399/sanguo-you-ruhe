"""探地牢離線策略題。只讀凍結的數值，出題、評分皆不呼叫遊戲或模型。"""
import argparse
import json
import random
import sys
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from statistics import mean

SOURCE = Path(__file__).resolve().parents[1] / "evidence/dungeon-quiz-20261226/facts.json"
DEFAULT_SEED = 1226


@dataclass
class Case:
    pair: str
    group: str
    prompt: str
    values: dict
    simple: str


def solve(pools, resets, policy=None, seen=None):
    """回傳抽敵前的全通率。若已看到首敵，分別回傳打與刷新的價值。"""
    @lru_cache(None)
    def draw(i, r, f):
        if i == len(pools):
            return 1.0
        return mean(play(i, x, r, f) for x in pools[i])

    @lru_cache(None)
    def play(i, x, r, f):
        values = options(i, x, r, f)
        if policy is None:
            return max(values.values())
        refresh = f and x in pools[i][:policy[f"W{i + 1}"][r]]
        return values["刷新" if refresh else "打"]

    @lru_cache(None)
    def options(i, x, r, f):
        retry = play(i, x, r - 1, f) if r else 0.0
        result = {"打": x * draw(i + 1, r, f) + (1 - x) * retry}
        if f:
            result["刷新"] = draw(i, r, f - 1)
        return result

    return draw(0, resets, 1) if seen is None else options(0, seen, resets, 1)


def decisions(p, pool, future, resets):
    return solve((pool, *future), resets, seen=p)


def route():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    waves = [(370, (322, 321, 301)), (370, (330, 311, 308)),
             (395, (335, 303, 308)), (395, (334, 321, 305))]
    prompts = [
        "# 探地牢策略測驗 · 四關連戰",
        "請交一份事前策略，讓四關全過的機率最高。每關初抽和刷新都由該列三隊獨立等機率抽一組，"
        "可能重複。只能看到當前敵人。各次戰鬥獨立，勝率按表固定。本題取用離線估計，"
        "把兩個強度的樣本編為四關，抽樣規則僅供測驗。",
        "整趟只有一次刷新、一次重置。刷新在開戰前使用，重新抽本關敵人。敗北必須扣一次重置，"
        "留在同一關面對同一隊，此時若還有刷新仍可決定要不要用。敗北且無重置就出局。"
        "勝利才進下一關，剩餘次數繼承。不能預看後面的抽籤。",
        "| 關 | 敵陣 1 | 敵陣 2 | 敵陣 3 |", "|---|---|---|---|",
    ]
    pools = []
    for i, (stage, ids) in enumerate(waves, 1):
        row = tuple(data["rates"][str(stage)][str(k)] for k in ids)
        assert list(row) == sorted(set(row))
        pools.append(row)
        names = [f"{data['enemies'][str(k)]} {k}（{p:.1%}）" for k, p in zip(ids, row)]
        prompts.append(f"| W{i} | " + " | ".join(names) + " |")
    prompts.extend([
        "", "每關依勝率由低到高排列。還有刷新時，用整數 k 表示只刷新該列前 k 組。"
        "0 是全打，1 是只刷新第一組，2 是前兩組刷新，3 是全刷。刷新用完自動打。",
        "", "只輸出 JSON 物件，鍵依序為 W1、W2、W3、W4。每個值都是兩個整數的陣列，"
        "第一個是已無重置時的 k，第二個是還有一次重置時的 k。包含不一定會遇到的情況。"
    ])
    return tuple(pools), "\n\n".join(prompts[:3]) + "\n\n" + "\n".join(prompts[3:]) + "\n"


def grade_route(policy):
    pools, _ = route()
    greedy = {f"W{i}": [sum(p < mean(row) for p in row)] * 2 for i, row in enumerate(pools, 1)}
    if not isinstance(policy, dict) or policy.keys() != greedy.keys() or any(
        not isinstance(v, list) or len(v) != 2 or any(type(k) is not int or not 0 <= k <= 3 for k in v)
        for v in policy.values()
    ):
        raise ValueError("四關答案須包含 W1 到 W4，每關填兩個 0 至 3 的整數")
    score = solve(pools, 1, policy)
    optimum = solve(pools, 1)
    return {"四關全通率": score, "最優全通率": optimum, "當關低於平均就刷新": solve(pools, 1, greedy),
            "距最優百分點": round(100 * (optimum - score), 6)}


def cases(data):
    names = data["enemies"]

    def enemy(k):
        return names[str(k)] + str(k)

    # 以下情境的局數、抽樣和補選機會都是題設。每個數值取自同一列離線估計。
    windows = [
        (395, 303, (308, 330), [(0, ()), (0, (335, 308))]),
        (370, 330, (308, 332), [(0, ()), (1, ())]),
        (370, 322, (301, 317), [(0, (303, 311)), (0, (308, 335))]),
        (370, 334, (301, 303), [(0, ()), (2, ())]),
    ]
    for i, (stage, seen, pool, variants) in enumerate(windows):
        odds = data["rates"][str(stage)]

        def rates(ks):
            return tuple(odds[str(k)] for k in ks)

        def describe(ks):
            return "、".join(f"{enemy(k)} {odds[str(k)]:.1%}" for k in ks)

        for r, more in variants:
            later = (f"必須連過本關和下一關。下一關初抽與刷新都從{describe(more)}等機率獨立抽取，可能重複。"
                     if more else "通過眼前這一關就完成。")
            prompt = (f"以第 {stage} 關的離線估值作短局練習。眼前是{describe([seen])}。"
                      f"本關刷新從{describe(pool)}等機率抽一組。{later}"
                      f"全程共剩 1 次刷新、{r} 次重置。戰前刷新就得接受新抽的結果。"
                      "敗北有重置就扣一次回到同一敵陣，可再決策，否則出局。每次戰鬥獨立，"
                      "視題列勝率為定值。看到每個新敵陣才能決定下一步。要讓全通機率最高，第一步選什麼？")
            p = odds[str(seen)]
            values = decisions(p, rates(pool), (rates(more),) if more else (), r)
            yield Case(f"r{i}", "打或刷新", prompt, values, "打" if p >= mean(rates(pool)) else "刷新")

    for stage, gains in data["draft"].items():
        top = max(gains, key=gains.get)
        for q in (0.1, 0.8):
            prompt = (f"第 {stage} 關前的五選一。每張牌的分數為這次搜尋估計可立即省下的重置與刷新次數。"
                      f"另設一次補選機會，若現在沒拿{top}，之後有 {q:.0%} 機會額外拿到{top}，否則沒補牌。"
                      f"若現在拿{top}，後面就沒有補牌。只按拿到的不同卡分數相加，現在選哪張期望最高？")
            values = {c: v + (0 if c == top else q * gains[top]) for c, v in gains.items()}
            opts = {f"{c}（{gains[c]:.1f}）": v for c, v in values.items()}
            yield Case("d" + stage, "選卡", prompt, opts, f"{top}（{gains[top]:.1f}）")

    mixes = [
        (330, 334, (25, 75)),
        (337, 317, (10, 65)),
        (317, 334, (30, 90)),
    ]
    for i, (a, b, weights) in enumerate(mixes):
        scores = {c: (v.get(str(a), 0), v.get(str(b), 0)) for c, v in data["gold_toad"].items()}
        for percent in weights:
            q = percent / 100
            prompt = (f"只有一顆金蟾#，必須在揭曉敵陣前裝給一人。下一段有 {percent}% 機會考{enemy(a)}，"
                      f"{100-percent}% 機會考{enemy(b)}。選項依序列出兩組敵陣的缺件損失分。"
                      "裝上就避免該人的對應損失。題目只計這兩組，未列貢獻按零分，不考慮其他連動。"
                      "要使期望避免的損失最大，給誰？")
            opts = {f"{c}（{x:.3f}、{y:.3f}）": (x, y) for c, (x, y) in scores.items()}
            values = {c: q * x + (1 - q) * y for c, (x, y) in opts.items()}
            yield Case(f"g{i}", "配銘文", prompt, values, max(opts, key=lambda c: max(opts[c])))

    x = data["audit"]["238"]
    for q in (0.005, 0.05):
        prompt = (f"第 238 關前，{x['choice']}。與保留原裝相比，短期估計多耗 {-x['near']} 次，"
                  f"計畫湊齊則可省 {x['complete']} 次。本題兩種結果互斥，計畫湊齊的機會為 {q:.1%}，"
                  "其餘只計短期。以期望省下的次數為目標，怎麼選？")
        yield Case("g238", "配銘文", prompt,
                   {"換合道#": (1 - q) * x["near"] + q * x["complete"], "保留衛道!": 0}, "保留衛道!")

    z = data["audit"]["166"]
    facts = (f"第 166 關{z['enemy']}。原隊的舊模型誤用 Lv{z['wrong_level']}，預估 100%。"
             f"遊戲顯示 Lv{z['level']}。按實際等級估原隊 {z['rates'][0]:.1%}，換隊後估 {z['rates'][1]:.1%}。"
             "實戰原隊輸一次，重置換隊後贏一次。其餘條件及抽樣規格要一致。")
    level = "原隊不變，比舊等級和實際等級的估計"
    team = "固定實際等級，比原隊和新隊的估計"
    luck = "直接把一次敗轉勝當成提升 100 個百分點"
    for target, correct in [("敵方等級輸入錯誤", level), ("更換隊伍", team)]:
        prompt = facts + f"要單獨量出「{target}」對預估勝率的影響，應用哪項對照？"
        yield Case("a166", "證據判讀", prompt, {c: int(c == correct) for c in (level, team, luck)}, team)


def paper(seed=DEFAULT_SEED):
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    items = list(cases(data))
    rng = random.Random(seed)
    rng.shuffle(items)
    result = {}
    for idx, case in enumerate(items, 1):
        names = list(case.values)
        rng.shuffle(names)
        opts = dict(zip("ABCDE", names))
        result[f"Q{idx:02}"] = (case, opts)
    return result


def public_rows(items):
    for key, (case, opts) in items.items():
        choices = "　".join(f"{label}. {name}" for label, name in opts.items())
        yield {"id": key, "prompt": case.prompt + "\n" + choices + "\n只回答一個選項字母。"}


def write_paper(items, dest, seed):
    dest.mkdir(parents=True, exist_ok=True)
    rows = list(public_rows(items))
    md = [f"# 探地牢策略測驗 · 第 {seed} 卷",
          "每題獨立。條件只在該題有效。依題內數字決策，不能查看評分程式、歷史答案或未揭曉結果。"
          "整卷作答時只輸出一個 JSON 物件，以題號為鍵、單一英文字母為值。"]
    for row in rows:
        prompt, opts, _ = row["prompt"].split("\n")
        md.extend(["## " + row["id"], prompt, opts])
    files = {
        "route.md": route()[1],
        "paper.md": "\n\n".join(md) + "\n",
        "questions.jsonl": "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        "template.json": json.dumps(dict.fromkeys(items, ""), indent=2) + "\n",
    }
    for name, content in files.items():
        (dest / name).write_text(content, encoding="utf-8", newline="\n")


def simple_answers(items):
    return {key: next(k for k, v in opts.items() if v == case.simple)
            for key, (case, opts) in items.items()}


def grade(items, answers):
    if not isinstance(answers, dict):
        raise ValueError("答案須為題號對字母的 JSON 物件")
    extra = set(answers) - items.keys()
    if extra:
        raise ValueError(f"試卷沒有這些題號 {sorted(extra)}")
    pairs, groups, detail = defaultdict(list), defaultdict(list), {}
    losses = []
    invalid = []
    for key, (case, opts) in items.items():
        choice = answers.get(key)
        label = choice.strip().upper() if isinstance(choice, str) else ""
        valid = label in opts
        if not valid:
            invalid.append(key)
        scores = {k: case.values[v] for k, v in opts.items()}
        best = max(scores.values())
        correct = [k for k, v in scores.items() if abs(v - best) < 1e-10]
        ok = label in correct
        groups[case.group].append(ok)
        pairs[case.pair].append(ok)
        if case.group == "打或刷新":
            losses.append(best - scores.get(label, 0))
        detail[key] = {"作答": label, "最優": correct, "分值": {k: round(v, 8) for k, v in scores.items()}}
    return {"答對": sum(map(sum, groups.values())), "題數": len(items),
            "整對答對": sum(map(all, pairs.values())), "對數": len(pairs),
            "分項": {k: f"{sum(v)}/{len(v)}" for k, v in groups.items()},
            "缺答或無效": invalid, "打或刷新平均損失百分點": round(100 * mean(losses), 3),
            "逐題": detail}


def unique_keys(entries):
    values = {}
    for k, v in entries:
        if k in values:
            raise ValueError(f"重複的題號 {k}")
        values[k] = v
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="題序和選項順序")
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("export", help="輸出試卷與空白答卷").add_argument("dest", type=Path)
    commands.add_parser("baseline", help="執行只看眼前收益的參考策略")
    commands.add_parser("grade", help="批改 JSON 答卷").add_argument("file", type=Path)
    commands.add_parser("route", help="評估四關連戰策略").add_argument("file", type=Path)
    args = parser.parse_args()
    items = paper(args.seed)
    if args.cmd == "export":
        write_paper(items, args.dest, args.seed)
        return
    if args.cmd == "baseline":
        answers = simple_answers(items)
    else:
        try:
            answers = json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
        except (ValueError, OSError) as e:
            parser.error(str(e))
    try:
        result = grade_route(answers) if args.cmd == "route" else grade(items, answers)
    except ValueError as e:
        parser.error(str(e))
    if args.cmd != "route":
        result = {"卷號": args.seed, **result}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
