import unittest
from decimal import Decimal, Inexact, Rounded, ROUND_CEILING, ROUND_FLOOR, localcontext

from sanguo.formulas import FormulaError, apply_pipeline, evaluate


class FormulaTests(unittest.TestCase):
    def test_decimal_arithmetic_and_variables(self):
        self.assertEqual(evaluate({"op": "add", "args": ["0.1", "0.2"]}), Decimal("0.3"))
        self.assertEqual(evaluate({"op": "multiply", "args": [{"var": "a"}, "1.5"]}, {"a": "12"}), Decimal("18"))

    def test_stacking_order_is_supplied_not_assumed(self):
        add = {"op": "add", "value": "20"}
        mul = {"op": "multiply", "value": "1.5"}
        self.assertEqual(apply_pipeline("100", [add, mul]), Decimal("180"))
        self.assertEqual(apply_pipeline("100", [mul, add]), Decimal("170"))

    def test_rounding_mode_and_stage_are_explicit(self):
        floor = {"op": "round", "places": 0, "mode": "floor"}
        mul = {"op": "multiply", "value": "2"}
        self.assertEqual(apply_pipeline("1.8", [floor, mul]), Decimal("2"))
        self.assertEqual(apply_pipeline("1.8", [mul, floor]), Decimal("3"))
        self.assertEqual(evaluate({"op": "round", "value": "-1.8", "places": 0, "mode": "floor"}), Decimal("-2"))
        self.assertEqual(evaluate({"op": "round", "value": "2.5", "places": 0, "mode": "half_even"}), Decimal("2"))
        self.assertEqual(evaluate({"op": "round", "value": "2.5", "places": 0, "mode": "half_up"}), Decimal("3"))

    def test_unknown_and_float_rejected(self):
        for value in [None, True, 0.1, "NaN", "Infinity", "1e999", {"var": "absent"}]:
            with self.subTest(value=value), self.assertRaises(FormulaError):
                evaluate(value)

    def test_invalid_code_operators_zero_division_and_rounding_rejected(self):
        for node in [
            "__import__('os').system('false')",
            {"op": "eval", "args": ["1"]},
            {"op": "divide", "args": ["1", "0"]},
            {"op": "subtract", "args": ["1"]},
            {"op": "round", "value": "2.5", "places": 0},
            {"op": "round", "value": "2.5", "places": 0, "mode": "guess"},
        ]:
            with self.subTest(node=node), self.assertRaises(FormulaError):
                evaluate(node)

    def test_expression_resource_limit(self):
        node = "1"
        for _ in range(34):
            node = {"op": "add", "args": [node, "1"]}
        with self.assertRaises(FormulaError):
            evaluate(node)

    def test_ambient_context_cannot_change_repeated_division(self):
        node = {"op": "divide", "args": [
            {"op": "divide", "args": ["2", "3"]}, "7",
        ]}
        expected = evaluate(node, precision=16)
        for rounding in (ROUND_FLOOR, ROUND_CEILING):
            with self.subTest(rounding=rounding), localcontext() as ambient:
                ambient.prec = 3
                ambient.rounding = rounding
                ambient.Emin = -1
                ambient.Emax = 1
                ambient.traps[Inexact] = True
                ambient.traps[Rounded] = True
                self.assertEqual(evaluate(node, precision=16), expected)
                self.assertEqual(evaluate({"op": "multiply", "args": ["1e50", "1e25"]}), Decimal("1e75"))
                self.assertTrue(ambient.traps[Inexact])
                self.assertEqual(ambient.prec, 3)

    def test_malformed_structured_input_has_uniform_error_type(self):
        for operation in ([], {}, None, True):
            with self.subTest(operation=operation), self.assertRaises(FormulaError):
                apply_pipeline("1", [{"op": operation, "value": "2"}])
            with self.subTest(operation=operation), self.assertRaises(FormulaError):
                evaluate({"op": operation, "args": ["1", "2"]})
        with self.assertRaises(FormulaError):
            evaluate({"op": "round", "value": "1.5", "places": 0, "mode": []})
        with self.assertRaises(FormulaError):
            evaluate({"var": "x"}, ["x"])


if __name__ == "__main__":
    unittest.main()
