"""Check source transfer and conditional arithmetic, not actual gameplay."""

from decimal import Decimal
from hashlib import sha256
import io
import contextlib
import json
from pathlib import Path
import unittest

from sanguo.cli import main
from sanguo.data import load_dataset


ROOT = Path(__file__).resolve().parents[1]
CLAIM = "claim:jushou-panel:liangmou-base-expression"


class ContentProbeTests(unittest.TestCase):
    def test_preserved_image_matches_source_hash(self):
        dataset = load_dataset(ROOT / "data")
        source = next(r for r in dataset["sources"] if r["id"] == "source:jushou-panel-20251011")
        actual = sha256((ROOT / "evidence/screenshots/jushou-20251011.jpg").read_bytes()).hexdigest()
        self.assertEqual(source["content_hash"], "sha256:" + actual)

    def test_reported_level5_expression_is_only_conditional_arithmetic(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(["skill-probe", "--data", str(ROOT / "data"), "--claim", CLAIM,
                         "--var", "self_attack=2060"])
        result = json.loads(output.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(result["domain"], "conditional_calculation")
        self.assertEqual(Decimal(result["value"]), Decimal("1736"))
        self.assertFalse(result["real_battle_validated"])
        self.assertNotIn("win_rate", result)

    def test_cli_rejects_duplicate_variable_values(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(["skill-probe", "--data", str(ROOT / "data"), "--claim", CLAIM,
                         "--var", "self_attack=2060", "--var", "self_attack=9999"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(output.getvalue())["status"], "error")


if __name__ == "__main__":
    unittest.main()
