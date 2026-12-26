"""探地牢雙敵決策題的獨立核算、資訊邊界及離線試卷驗證。"""
import itertools
import json
import re
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from tools.dungeon_draft import (
    DATA, MODES, PLANS, best, check_probes, export, fill, grade, mask_audit, paper, probe_choice,
    prompt, read, score,
)


def enumerate_worlds(case, plan):
    """每 100 份權重逐項配到四個世界，直接選合法隊伍。"""
    total = 0
    for signal, side in itertools.product(range(2), repeat=2):
        codes = plan[1:3] if signal == 0 else plan[3:]
        chance = case.chance if signal == 0 else 10 - case.chance
        weight = case.strength if signal == side else 10 - case.strength
        col = (2 if plan[0] == "B" else 0) + (1 if codes[0] == "Y" else 0)
        legal = [case.values[side * 2][col]]
        if "LR"[side] == codes[1]:
            legal.append(case.values[side * 2 + 1][col])
        total += chance * weight * max(legal)
    return total


class DraftTest(unittest.TestCase):
    def test_every_action_and_optimal_policy(self):
        self.assertEqual(len(PLANS), 32)
        for seed in (1227, 87):
            cases = paper(seed)
            self.assertEqual(len(cases), 48)
            for case in cases.values():
                values = {p: enumerate_worlds(case, p) for p in PLANS}
                self.assertEqual(values, {p: score(case, p) for p in PLANS})
                self.assertEqual(values[best(case)], max(values.values()))
                self.assertEqual(values[best(case, static=True)],
                                 max(s for p, s in values.items() if p[1:3] == p[3:]))
                self.assertEqual(len({t[0] for t in PLANS if values[t] == max(values.values())}), 1)
        self.assertEqual(sorted(score(c, best(c)) for c in paper(87).values()),
                         sorted(score(c, best(c)) for c in paper().values()))

    def test_hand_calculation(self):
        z = paper()
        self.assertEqual(best(z["D03"]), "AYLYR")
        # 左增援 8650、右基本 5175；乙改用左基本 7295、右增援 6215。
        self.assertEqual(score(z["D03"], "AYLYR"), 8 * (9 * 8650 + 5175) + 2 * (7295 + 9 * 6215))
        self.assertEqual(best(z["D22"]), "BYLYR")
        self.assertEqual(best(z["D19"]), "BYLYL")
        self.assertEqual(best(z["D30"]), "BYLYL")
        self.assertEqual(score(z["D19"], "BYLYL"), 734020)
        self.assertEqual(score(z["D19"], "BYLYR"), 726440)

    def test_hidden_values_are_never_in_the_prompt_or_probe_choice(self):
        for c in paper().values():
            altered = replace(c, values=tuple(tuple(10000 - x if j == c.missing[i] else x
                                                     for j, x in enumerate(row)) for i, row in enumerate(c.values)))
            for mode in ("blind", "probe"):
                self.assertEqual(prompt(c, mode), prompt(altered, mode))
            self.assertEqual(probe_choice(c), probe_choice(altered))
            self.assertEqual(fill(c.visible("blind")), fill(altered.visible("blind")))
            for i in range(4):
                after = c.visible("probe", i)
                self.assertEqual(sum(row.count(None) for row in after), 3)
                self.assertEqual(after[i], c.values[i])
                for j in range(4):
                    if j != i:
                        self.assertEqual(after[j], c.visible("blind")[j])
        with self.assertRaises(ValueError):
            c.visible("blind", 0)
        with self.assertRaises(ValueError):
            c.visible("probe", 4)

    def test_partial_answer_and_ties(self):
        z = paper()
        answers = {k: best(c) for k, c in z.items()}
        answers.update(D05="AYRYR", D34="BYRYR")
        self.assertEqual(grade(z, answers)["總計"]["四種情報條件全對"], 12)
        answers["D03"] = "BYRYR"
        answers["D04"] = "AXLXR because"
        del answers["D02"]
        r = grade(z, answers)
        self.assertEqual(set(r["總計"]["無效題號"]), {"D04", "D02"})
        self.assertEqual(r["逐題"]["D04"]["得分"], 0)
        self.assertEqual(r["逐題"]["D03"]["先手損失"], 221)
        self.assertEqual(r["逐題"]["D03"]["應變損失"], 1407.2)
        with self.assertRaises(ValueError):
            grade(z, {"D49": "AYRYR"})
        with self.assertRaises(ValueError):
            check_probes(z, dict.fromkeys(z, "12"))
        with self.assertRaises(ValueError):
            check_probes(z, {})

    def test_files_and_laptop_inputs(self):
        z = paper()
        with tempfile.TemporaryDirectory() as td:
            for mode in (*MODES, "second"):
                folder = Path(td) / mode
                export(z, folder, "probe" if mode == "second" else mode,
                       dict.fromkeys(z, "2") if mode == "second" else None, jobs=True)
                items = [json.loads(row) for row in (folder / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
                self.assertEqual([x["id"] for x in items], list(z))
                self.assertEqual(read(folder / "template.json"), dict.fromkeys(z, ""))
                for x in items:
                    self.assertEqual(set(x), {"id", "prompt"})
                    f = folder / "jobs" / (x["id"] + ".json")
                    self.assertLess(len(f.read_bytes()), 2000)
                    self.assertEqual(read(f)["input"], x["prompt"])
                    self.assertEqual(x["prompt"].count("| ?"), {"full": 0, "blind": 4, "probe": 4, "second": 3}[mode])
                with self.assertRaises(FileExistsError):
                    export(z, folder, "full")
            bad = Path(td) / "dup.json"
            bad.write_text('{"D01":"AYLYR","D01":"BYLYL"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                read(bad)

    def test_desk_is_current(self):
        html = (DATA / "desk.html").read_text(encoding="utf-8")
        boards = json.loads(re.search(r'<script id="fixtures" type="application/json">(.*?)</script>', html, re.S)[1])
        self.assertEqual(len(boards), 12)
        for name, c in paper().items():
            b = boards[c.group - 1]
            self.assertEqual(b["ids"][f"{c.chance}{c.strength}"], name)
            for k in ("lock", "later", "enemies", "recruits", "values", "missing"):
                self.assertEqual(b[k], json.loads(json.dumps(getattr(c, k))))

    def test_all_mask_permutations(self):
        a = mask_audit(paper())
        self.assertEqual(a["題目與遮法組合數"], 1152)
        self.assertEqual(a["按決策影響查比不查好、平、差"], [229, 911, 12])


if __name__ == "__main__":
    unittest.main()
