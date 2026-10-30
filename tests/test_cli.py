import contextlib
import io
import json
from pathlib import Path
import unittest

from sanguo.cli import main


DATA = Path(__file__).resolve().parents[1] / "data"


class CliTests(unittest.TestCase):
    def invoke(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(list(args))
        return code, json.loads(output.getvalue())

    def test_real_game_stays_blocked_despite_structurally_valid_data(self):
        code, result = self.invoke("simulate", "--data", str(DATA))
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "blocked")
        self.assertTrue(result["data_valid"])
        self.assertFalse(result["real_game_ready"])
        self.assertFalse(result["verified_game_adapter"])
        self.assertNotIn("win_rate", result)

    def test_missing_data_is_an_error_not_an_empty_success(self):
        code, result = self.invoke("validate", "--data", str(DATA / "does-not-exist"))
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "error")

    def test_synthetic_output_cannot_be_mistaken_for_real_victory(self):
        code, result = self.invoke("synthetic-demo", "--seed", "7")
        self.assertEqual(code, 0)
        self.assertEqual(result["domain"], "synthetic")
        self.assertEqual(result["status"], "completed")
        self.assertIsNone(result["battle_outcome"])


if __name__ == "__main__":
    unittest.main()
