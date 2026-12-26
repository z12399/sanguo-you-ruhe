"""手算、交叉檢查和公開試卷的一致性。"""
import json
import tempfile
import unittest
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean

from tools.dungeon_quiz import (
    SOURCE, decisions, grade, grade_route, paper, public_rows, route, simple_answers, unique_keys, write_paper,
)


class DungeonQuizTests(unittest.TestCase):
    def test_reset_changes_choice(self):
        # 零重置，刷新後的平均為 0.525。有一次重置，先打失敗還可刷新。
        for r, direct, refresh in [(0, .425, .525), (1, .726875, .571875)]:
            values = decisions(.425, (.975, .075), (), r)
            self.assertAlmostEqual(values["打"], direct)
            self.assertAlmostEqual(values["刷新"], refresh)

    def test_keep_last_refresh(self):
        # 本關成功後，遇到弱隊直接打，遇到強隊再抽。不能預知抽樣結果。
        values = decisions(.625, (.975, .425), ((.025, .975),), 0)
        self.assertAlmostEqual(values["打"], .625 * (.975 + .5) / 2)
        self.assertAlmostEqual(values["刷新"], .70 * .5)
        # 刷新後不能追加免費重抽。最後一個重置仍可再打一次。
        self.assertEqual(decisions(0, (1,), ((0, 0),), 2), {"打": 0, "刷新": 0})
        self.assertAlmostEqual(decisions(.5, (0,), (), 1)["打"], .75)

    def test_shuffling_does_not_change_actions(self):
        # 各列按題設次序手算，不以評分函式生成標準答案。
        expected = {
            "d176": ["鞠義", "陳武"], "d201": ["王越", "凌操"], "d256": ["廖化", "關羽"],
            "g0": ["孫匡", "甄姬"], "g1": ["卑彌呼", "甄姬"], "g2": ["孫匡", "卑彌呼"],
            "g238": ["保留衛道!", "換合道#"], "r0": ["刷新", "打"], "r1": ["刷新", "打"],
            "r2": ["刷新", "打"], "r3": ["刷新", "刷新"], "a166": ["原隊不變", "固定實際等級"],
        }
        for seed in [1226, 83]:
            items = paper(seed)
            self.assertEqual(Counter(c.pair for c, _ in items.values()), {k: 2 for k in expected})
            answers = {}
            for key, (c, opts) in items.items():
                second = any(p in c.prompt for p in (
                    "80% 機會額外", "有 75% 機會考伏皇后", "有 65% 機會考戲志才", "有 90% 機會考嚴顏",
                    "為 5.0%", "更換隊伍", "1 次重置", "2 次重置",
                )) or (c.pair == "r0" and "下一關" in c.prompt) or (c.pair == "r2" and "孟達" in c.prompt)
                desired = expected[c.pair][int(second)]
                answers[key] = next(k for k, v in opts.items() if v.startswith(desired))
            got = grade(items, answers)
            self.assertEqual((got["答對"], got["整對答對"], got["打或刷新平均損失百分點"]), (24, 12, 0))
            base = grade(items, simple_answers(items))
            self.assertEqual((base["答對"], base["整對答對"]), (13, 1))

    def test_input(self):
        items = paper()
        with self.assertRaises(ValueError):
            json.loads('{"Q01":"D","Q01":"E"}', object_pairs_hook=unique_keys)
        with self.assertRaises(ValueError):
            grade(items, {"unknown": "A"})
        empty = grade(items, {"Q01": "Z", "Q02": ["A"]})
        self.assertEqual((empty["答對"], len(empty["缺答或無效"])), (0, 24))

    def test_four_waves(self):
        # 獨立列舉四次初抽和一次刷新。只把當前抽到的序號交給策略。
        pools, _ = route()
        def enumerate_draws(policy, draws):
            def clear(i, can_retry, can_refresh, retained=None):
                if i == 4:
                    return 1.
                j = draws[i] if retained is None else retained
                if can_refresh and j < policy[f"W{i+1}"][can_retry]:
                    can_refresh = False
                    j = draws[4]
                p = pools[i][j]
                success = p * clear(i + 1, can_retry, can_refresh)
                if not can_retry:
                    return success
                return success + (1 - p) * clear(i, False, can_refresh, j)
            return clear(0, True, True)

        best = {"W1": [0, 0], "W2": [1, 0], "W3": [1, 1], "W4": [1, 1]}
        self.assertEqual(grade_route(best)["距最優百分點"], 0)
        for policy in [best, dict.fromkeys(best, [0, 0]), dict.fromkeys(best, [2, 1])]:
            exact = mean(enumerate_draws(policy, draws) for draws in product(range(3), repeat=5))
            self.assertAlmostEqual(grade_route(policy)["四關全通率"], exact)
        for wrong in [{}, {**best, "W2": [True, 3]}, {**best, "W1": [0, -1]}]:
            with self.assertRaises(ValueError):
                grade_route(wrong)

    def test_export(self):
        items = paper()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            write_paper(items, folder, 1226)
            for file in folder.iterdir():
                self.assertEqual(file.read_text(encoding="utf-8"),
                                 (SOURCE.parent / "sample" / file.name).read_text(encoding="utf-8"))
            questions = [json.loads(s) for s in (folder / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(questions, list(public_rows(items)))
            self.assertTrue(all(set(x) == {"id", "prompt"} for x in questions))
            self.assertEqual(json.loads((folder / "template.json").read_text()), dict.fromkeys(items, ""))


if __name__ == "__main__":
    unittest.main()
