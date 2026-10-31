from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import unittest

from sanguo.native_random import (
    NativeRandomError, RandomTape, check_success, choose_cards,
    choose_cards_in_field, get_random_value, reset_position,
)


ROOT = Path(__file__).resolve().parents[1]
ORACLE = ROOT / "outputs/native-oracle-20261031/rng-oracle-samples.json"
ORACLE_SHA = "2a4c29b1afeeda898e20256f991b8153f9fd6b20875bfb6b46a330d7e7bdfc7e"


def card(identifier, position, state=2):
    return {"id": identifier, "position": position, "state": state}


def ids(result):
    return [c["id"] for c in result["cards"]]


class NativeTapeTests(unittest.TestCase):
    def test_native_golden_cycle_and_reset(self):
        # Recorded actual AArch64 getter/reset instructions, not Python RNG.
        tape = [1, 100, 50]
        position = 0
        observed = []
        for _ in range(8):
            result = get_random_value(tape, position)
            position = result["position"]
            observed.append((result["value"], position))
            self.assertEqual(result["consumption"], 1)
        self.assertEqual(observed, [(1, 1), (100, 2), (50, 3), (1, 1),
                                    (100, 2), (50, 3), (1, 1), (100, 2)])
        reset = reset_position(tape, position)
        self.assertEqual(reset["position"], 0)
        self.assertEqual(reset["consumption"], 0)
        self.assertEqual(tape, [1, 100, 50])

    def test_last_position_is_kept_until_next_getter_and_large_start_wraps(self):
        self.assertEqual(get_random_value([1, 100, 50], 2)["position"], 3)
        for start in [3, 5]:
            result = get_random_value([1, 100, 50], start)
            self.assertEqual((result["value"], result["position"]), (1, 1))
            self.assertTrue(result["trace"][0]["wrapped_before_read"])

    def test_empty_tape_returns_zero_without_advancing_even_nonzero_position(self):
        result = get_random_value([], 7)
        self.assertEqual((result["value"], result["position"], result["consumption"]), (0, 7, 0))
        self.assertEqual(result["read_calls"], 1)
        self.assertFalse(result["normal_generated_tape"])

    def test_getter_ignores_requested_range_arguments(self):
        result = get_random_value([50], minimum=999, maximum=-100)
        self.assertEqual(result["value"], 50)
        self.assertEqual(result["trace"][0]["ignored_range"], [999, -100])

    def test_getter_preserves_signed8_for_serialized_and_signed_input(self):
        values, position = [], 0
        for _ in range(4):
            result = get_random_value([0, 127, 128, 255], position)
            values.append(result["value"])
            position = result["position"]
        self.assertEqual(values, [0, 127, -128, -1])
        self.assertEqual(get_random_value([-128, -1])["value"], -128)

    def test_tape_is_an_immutable_snapshot_of_original_list(self):
        source = [1, 100]
        tape = RandomTape(source)
        source[0] = 2
        self.assertEqual(get_random_value(tape)["value"], 1)
        self.assertTrue(tape.generated_domain)
        self.assertFalse(RandomTape([0, 127]).generated_domain)

    @unittest.skipUnless(ORACLE.exists(), "Local executed native oracle samples are not committed")
    def test_all_144_executed_native_getter_samples_and_18_resets(self):
        self.assertEqual(hashlib.sha256(ORACLE.read_bytes()).hexdigest(), ORACLE_SHA)
        oracle = json.loads(ORACLE.read_text(encoding="utf-8"))
        self.assertEqual((oracle["case_count"], oracle["read_count"]), (18, 144))
        self.assertEqual(oracle["imports_called"], [])
        self.assertEqual(oracle["native_function_overrides"], [])
        for index, case in enumerate(oracle["cases"]):
            position = case["start_position"]
            for expected in case["reads"]:
                result = get_random_value(case["raw_bytes"], position)
                self.assertEqual({k: result[k] for k in ("value", "position")}, expected, index)
                position = result["position"]
            self.assertEqual(reset_position(case["raw_bytes"], position)["position"], case["reset_position"])


class NativeSamplingTests(unittest.TestCase):
    def test_swap_last_selection_and_position_sorted_output(self):
        pool = [card("a", 5), card("b", 1), card("c", 3), card("d", 0)]
        result = choose_cards(pool, 3, [1, 100, 50])
        self.assertEqual(ids(result), ["d", "b", "a"])
        self.assertEqual(result["consumption"], 3)
        self.assertEqual(result["position"], 3)
        picks = [e for e in result["trace"] if e["op"] == "sample_without_replacement"]
        self.assertEqual([p["selected_id"] for p in picks], ["b", "d", "a"])
        self.assertEqual(picks[0]["pool_ids_after_swap_last"], ["a", "d", "c"])

    def test_equal_position_keeps_extraction_order(self):
        result = choose_cards([card("a", 7), card("b", 7), card("c", 7)], 3, [2, 1, 0])
        self.assertEqual(ids(result), ["c", "b", "a"])

    def test_nonpositive_and_empty_requests_have_no_reads(self):
        for requested in [0, -1, -100]:
            result = choose_cards([card("a", 0)], requested, [1], position=2)
            self.assertEqual((ids(result), result["consumption"], result["position"]), ([], 0, 2))
        self.assertEqual(choose_cards([], 10, [1])["consumption"], 0)

    def test_generic_full_selection_still_consumes_each_byte_without_extra_draw(self):
        result = choose_cards([card("a", 0), card("b", 1)], 100, [1])
        self.assertEqual(ids(result), ["a", "b"])
        self.assertEqual(result["consumption"], 2)
        self.assertEqual(result["read_calls"], 2)

    def test_field_full_fast_path_preserves_original_order_and_consumes_nothing(self):
        field = [card("c", 2), card("a", 0), card("b", 1)]
        result = choose_cards_in_field(field, 3, [1, 100], position=2)
        self.assertEqual(ids(result), ["c", "a", "b"])
        self.assertEqual((result["consumption"], result["read_calls"], result["position"]), (0, 0, 2))

    def test_field_fast_get_all_filters_state2_without_sorting_or_reading(self):
        field = [card("a", 2), card("dead", 0, 3), card("b", 1)]
        result = choose_cards_in_field(field, 3, [1, 100])
        self.assertEqual(ids(result), ["a", "b"])
        self.assertEqual(result["consumption"], 0)

    def test_raw_field_size_can_force_sample_even_when_all_active_cards_are_requested(self):
        field = [card("a", 2), card("dead", 0, 3), card("b", 1)]
        result = choose_cards_in_field(field, 2, [1, 100])
        self.assertEqual(ids(result), ["b", "a"])
        self.assertEqual(result["consumption"], 2)

    def test_null_field_slots_are_skipped_but_count_toward_fast_path_raw_size(self):
        field = [None, card("a", 2), card("dead", 0, 3), card("b", 1)]
        fast = choose_cards_in_field(field, 4, [1, 100])
        sampled = choose_cards_in_field(field, 2, [1, 100])
        self.assertEqual(ids(fast), ["a", "b"])
        self.assertEqual(fast["consumption"], 0)
        self.assertEqual(ids(sampled), ["b", "a"])
        self.assertEqual(sampled["consumption"], 2)

    def test_nonnull_exclude_forces_sampling_even_if_all_filtered_candidates_selected(self):
        field = [card("c", 2), card("a", 0), card("b", 1)]
        result = choose_cards_in_field(field, 100, [1, 100], exclude="not-in-field")
        self.assertEqual(ids(result), ["a", "b", "c"])
        self.assertEqual(result["consumption"], 3)
        self.assertEqual(result["position"], 1)

    def test_filtered_field_removes_non_state2_and_exact_excluded_instance(self):
        field = [card("a", 0), card("dead", 2, 3), card("c", 1), card("d", 3)]
        result = choose_cards_in_field(field, 2, [1, 100], exclude={"id": "a"})
        self.assertEqual(ids(result), ["c", "d"])
        self.assertEqual(result["consumption"], 2)

    def test_empty_tape_sampling_uses_zero_remainder_but_no_bytes(self):
        result = choose_cards([card("a", 0), card("b", 1), card("c", 2)], 3, [])
        self.assertEqual(ids(result), ["a", "b", "c"])
        self.assertEqual((result["consumption"], result["read_calls"], result["position"]), (0, 3, 0))
        self.assertFalse(result["normal_generated_tape"])

    def test_modulo_sampling_of_generated_one_to_hundred_has_residue_bias(self):
        pool = [card("a", 0), card("b", 1), card("c", 2)]
        counts = Counter(ids(choose_cards(pool, 1, [byte]))[0] for byte in range(1, 101))
        self.assertEqual(counts, {"a": 33, "b": 34, "c": 33})

    def test_negative_sampling_byte_is_explicitly_rejected_with_consumed_state(self):
        pool, tape = [card("a", 0), card("b", 1)], [255]
        with self.assertRaises(NativeRandomError) as failure:
            choose_cards(pool, 1, tape)
        diag = failure.exception.diagnostic
        self.assertEqual((diag["consumption"], diag["position"]), (1, 1))
        self.assertEqual(diag["trace"][-1]["native_signed_remainder"], -1)
        self.assertFalse(diag["trace"][-1]["python_negative_index_used"])
        self.assertEqual(tape, [255])

    def test_sampler_does_not_modify_input_cards_tape_or_nested_values(self):
        pool, tape = [card("a", 0), card("b", 1)], [1, 100]
        pool[0]["details"] = {"hp": 10}
        before = deepcopy((pool, tape))
        result = choose_cards(pool, 2, tape)
        result["cards"][0]["details"]["hp"] = 1
        self.assertEqual((pool, tape), before)


class NativeSuccessTests(unittest.TestCase):
    def test_probability_100_zero_and_negative_all_consume_a_value(self):
        for parameter, expected in [(100, True), (0, False), (-1, False)]:
            result = check_success(parameter, [1], turn_count=99999)
            self.assertEqual(result["success"], expected)
            self.assertEqual((result["consumption"], result["position"], result["turn_count"]), (1, 1, 99999))

    def test_empty_zero_check_succeeds_and_is_marked_as_decoder_boundary(self):
        result = check_success(0, [], position=7)
        self.assertTrue(result["success"])
        self.assertEqual((result["consumption"], result["read_calls"], result["position"]), (0, 1, 7))
        self.assertFalse(result["normal_generated_tape"])
        self.assertTrue(result["trace"][-1]["empty_tape_zero_threshold_success_is_not_normal_generation"])

    def test_probability_comparison_uses_signed_byte(self):
        self.assertTrue(check_success(0, [255])["success"])
        self.assertTrue(check_success(-128, [128])["success"])
        self.assertFalse(check_success(-129, [128])["success"])
        self.assertFalse(check_success(100, [127])["success"])

    def test_101_to_199_are_strict_cooldowns_and_do_not_read_or_normalize(self):
        for parameter, count, expected in [(101, 1, False), (101, 2, True), (199, 99, False), (199, 100, True)]:
            result = check_success(parameter, [1], position=2, turn_count=count)
            self.assertEqual(result["success"], expected)
            self.assertEqual((result["consumption"], result["read_calls"], result["position"]), (0, 0, 2))
        self.assertEqual(check_success(101, [1], turn_count=99999)["turn_count"], 99999)

    def test_200_to_299_normalizes_only_once_and_ignores_sticky_for_result(self):
        self.assertEqual(check_success(200, [], turn_count=99999)["turn_count"], 1)
        self.assertTrue(check_success(200, [], turn_count=99999)["success"])
        self.assertFalse(check_success(299, [], turn_count=99999)["success"])
        once = check_success(299, [], turn_count=199997)
        self.assertEqual(once["turn_count"], 99999)
        self.assertTrue(once["success"])
        sticky = check_success(200, [], turn_count=0, sticky=True)
        self.assertFalse(sticky["success"])
        self.assertTrue(sticky["sticky"])
        self.assertEqual(sticky["consumption"], 0)

    def test_300_plus_sets_sticky_on_strict_threshold_then_retains_it(self):
        self.assertFalse(check_success(300, [], turn_count=0)["success"])
        first = check_success(301, [1], turn_count=2)
        self.assertTrue(first["success"])
        self.assertTrue(first["sticky"])
        again = check_success(999, [1], turn_count=0, sticky=first["sticky"])
        self.assertTrue(again["success"])
        self.assertEqual((again["consumption"], again["read_calls"]), (0, 0))

    def test_sticky_does_not_force_probability_branch_or_reset_counter(self):
        result = check_success(0, [100], turn_count=17, sticky=True)
        self.assertFalse(result["success"])
        self.assertTrue(result["sticky"])
        self.assertEqual(result["turn_count"], 17)

    def test_all_result_apis_report_consumption_position_and_trace(self):
        results = [get_random_value([1]), reset_position([1], 1),
                   choose_cards([], 1, [1]), choose_cards_in_field([], 1, [1]),
                   check_success(101, [1])]
        for result in results:
            self.assertIn("position", result)
            self.assertIn("consumption", result)
            self.assertIsInstance(result["trace"], list)

    def test_malformed_native_inputs_are_rejected(self):
        for tape in [[256], [-129], [True], [1.0], "1"]:
            with self.subTest(tape=tape), self.assertRaises(NativeRandomError):
                get_random_value(tape)
        for call in [lambda: get_random_value([1], -1), lambda: check_success(True, [1]),
                     lambda: check_success(300, [1], sticky=1),
                     lambda: check_success(300, [1], turn_count=1 << 31),
                     lambda: choose_cards([card("a", 0)], 1.0, [1]),
                     lambda: choose_cards_in_field([{"id": "a", "position": 0}], 0, [1], exclude="a")]:
            with self.assertRaises(NativeRandomError):
                call()


if __name__ == "__main__":
    unittest.main()
