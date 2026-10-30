import unittest

from sanguo.analysis import paired_score_difference, summarize_outcomes, wilson_interval


class AnalysisTests(unittest.TestCase):
    def test_wilson_hand_checked_reference(self):
        interval = wilson_interval(5, 10)
        self.assertAlmostEqual(interval["lower"], 0.2365930905, places=9)
        self.assertAlmostEqual(interval["upper"], 0.7634069095, places=9)

    def test_small_sample_all_wins_is_not_certainty(self):
        result = wilson_interval(1, 1)
        self.assertLess(result["lower"], 0.21)
        self.assertIsNone(wilson_interval(0, 0)["estimate"])

    def test_failed_trials_block_inference(self):
        result = summarize_outcomes(["win", "incomplete"])
        self.assertEqual(result["completed"], 1)
        self.assertFalse(result["inference_ready"])
        self.assertIsNone(result["win_interval_95"])
        self.assertEqual(result["counts"]["incomplete"], 1)

    def test_draw_is_separate_and_nonwin(self):
        result = summarize_outcomes(["win", "draw"])
        self.assertEqual(result["win_interval_95"]["estimate"], 0.5)
        self.assertEqual(result["draw_fraction"], 0.5)

    def test_paired_constant_improvement(self):
        result = paired_score_difference([
            {"pair_id": "battle-1", "a": 12, "b": 10},
            {"pair_id": "battle-2", "a": 22, "b": 20}])
        self.assertEqual(result["mean_a_minus_b"], 2)
        self.assertEqual(result["standard_error"], 0)

    def test_duplicate_pair_and_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            paired_score_difference([{"pair_id": "same", "a": 1, "b": 0}] * 2)
        with self.assertRaises(ValueError):
            paired_score_difference([{"pair_id": "one", "a": float("nan"), "b": 1}])
        with self.assertRaises(ValueError):
            wilson_interval(True, 1)

    def test_finite_operands_with_overflowing_difference_rejected(self):
        with self.assertRaises(ValueError):
            paired_score_difference([{"pair_id": "overflow", "a": 1e308, "b": -1e308}])


if __name__ == "__main__":
    unittest.main()
