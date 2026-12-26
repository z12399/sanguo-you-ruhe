"""重建地牢換裝卷，檢查時間切分、題面洩漏與並列評分。"""
import copy
import itertools
import json
import runpy
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from statistics import mean

from tools.dungeon_transfer import (
    DATA, PRACTICE, baseline, cases, expected, export, grade, identity, loss, prompt, read, visible,
)


class TransferTests(unittest.TestCase):
    def test_reference_and_deck_split(self):
        data = read(DATA)
        check = runpy.run_path(str(DATA.parent / "check.py"))
        check["validate"](data)
        all_rows = cases("all")
        train, test, short = (cases(k) for k in ("practice", "test", "short"))
        self.assertEqual([len(train), len(test), len(short)], [47, 189, 21])
        self.assertEqual(set(train) | set(test), set(all_rows))
        self.assertFalse(set(train) & set(test))
        self.assertTrue(short.keys() <= test.keys())
        self.assertEqual({c["enemy"] for c in train.values()}, PRACTICE)
        self.assertFalse({c["enemy"] for c in test.values()} & PRACTICE)
        self.assertEqual(len({c["enemy"] for c in short.values()}), len(short))
        old = {k for x in all_rows.values() for k, _ in check["keys"](x, False)}
        new = [k for x in all_rows.values() for k, _ in check["keys"](x, True)]
        self.assertEqual(len(new), len(set(new)))
        self.assertFalse(old.intersection(new))

    def test_no_new_values_in_prompt_order_or_shortlist(self):
        data = read(DATA)
        altered = copy.deepcopy(data)
        for c in altered["cases"]:
            for s in c["scores"]:
                s[2] = 10000 - s[2]
        for part in ("short", "all"):
            z = cases(part, data=data)
            zz = cases(part, data=altered)
            self.assertEqual(list(z), list(zz))
            for k, row in z.items():
                self.assertEqual(visible(row), visible(zz[k]))
                self.assertEqual(identity(row), identity(zz[k]))
                for mode in ("skills", "names", "numbers"):
                    q = prompt(visible(row), mode)
                    self.assertEqual(q, prompt(visible(zz[k]), mode))
                    self.assertNotIn("{", q)
                    self.assertNotIn("None", q)

    def test_choice_order_and_tie_averaging(self):
        for r in cases("all").values():
            # 獨立枚舉所有兩字母順序，參考策略只保留按舊分排序前兩名的組合。
            opts = r["scores"]
            wanted = sorted([v for _, v, _ in opts], reverse=True)[:2]
            allowed = [(a, b) for a, b in itertools.permutations(opts, 2) if [a[1], b[1]] == wanted]
            ceiling = max(v[2] for v in opts)
            ref = mean(ceiling - a[2] for a, b in allowed), mean(ceiling - max(a[2], b[2]) for a, b in allowed)
            self.assertEqual(expected(r, True), ref)
            self.assertLessEqual(ref[1], ref[0])
        self.assertEqual(baseline(cases("test")), baseline(cases("test", seed=33)))
        self.assertEqual(baseline(cases("test"))["舊分前二"]["逐題平均損失"], [98.74, 33.14])
        self.assertEqual(baseline(cases("test"))["比較數量"], [189, 378, 1142])

    def test_mengda_practice_and_bad_format(self):
        z = cases("practice")
        key = "T1227-1e816d4b"
        row = z[key]
        self.assertEqual(row["enemy"], 335)
        self.assertEqual(row["scores"][3], ["饕餮#", 8490, 6740])
        self.assertEqual(loss(row, (3, 0)), (1500, 0))
        self.assertEqual(loss(row, (0, 3)), (0, 0))
        for illegal in ("", "AA", "AZ", "AD because", "ad", ["A", "D"], None):
            result = grade({key: row}, {key: illegal})
            self.assertEqual(result["無效題號"], [key])
            self.assertEqual(result["逐題損失"][key], [8240, 8240])
        self.assertEqual(grade({key: row}, {})["無效題號"], [key])
        self.assertEqual(grade({key: row}, {key: " DA\n"})["逐題損失"][key], [1500, 0])
        with self.assertRaises(ValueError):
            grade(z, {"bad": "AD"})

    def test_equal_scores_do_not_inflate_hits(self):
        z = cases("test")
        oracle = {}
        for key, r in z.items():
            best = max(range(len(r["scores"])), key=lambda i: r["scores"][i][2])
            oracle[key] = chr(65 + best) + ("B" if best == 0 else "A")
        results = grade(z, oracle)["總計"]
        self.assertEqual(results["題數"], 189)
        self.assertEqual(results["只計選項有分差的題目"]["題數"], 164)
        self.assertEqual(results["有分差且有效的精確最佳題數"], [164, 164])
        self.assertEqual(results["各敵陣等權平均損失"], [0, 0])

    def test_export(self):
        z = cases("short")
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "student"
            export(z, dest, "names", jobs=True)
            for filename in ("questions.jsonl", "template.json"):
                self.assertEqual((dest / filename).read_text(encoding="utf-8"),
                                 (DATA.parent / "short" / filename).read_text(encoding="utf-8"))
            questions = [json.loads(x) for x in (dest / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual([x["id"] for x in questions], list(z))
            self.assertEqual(read(dest / "template.json"), dict.fromkeys(z, ""))
            for q in questions:
                self.assertEqual(set(q), {"id", "prompt"})
                self.assertEqual(read(dest / "jobs" / (q["id"] + ".json"))["input"], q["prompt"])
            with self.assertRaises(FileExistsError):
                export(z, dest)
            bad = Path(folder) / "bad.json"
            bad.write_text('{"a":"AB","a":"AC"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                read(bad)

    def test_301_pairs(self):
        x = read(DATA)["openings"]
        self.assertEqual(x["scores600"], [9845, 9630])
        self.assertEqual(Counter((q > l) - (q < l) for i, g, q, l in x["rows160"]), {1: 42, -1: 14, 0: 1})
        varied = [q - l for i, g, q, l in x["rows160"] if i == 2]
        self.assertEqual((len(varied), sum(x < 0 for x in varied)), (8, 7))


if __name__ == "__main__":
    unittest.main()
