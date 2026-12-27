import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "测试 space"
        shutil.copytree(ROOT / "examples", self.root)
        self.path = self.root / "case.json"
        self.doc = json.loads(self.path.read_text(encoding="utf8"))

    def verify(self, code, raw=None):
        self.path.write_text(raw if raw is not None else json.dumps(self.doc), encoding="utf8")
        p = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/check.py"), str(self.path)],
                           capture_output=True, cwd=self.root)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        result = json.loads(p.stdout)
        self.assertEqual(result["status"], ["PASS", "FAIL", "INVALID"][code])
        return result

    def test_example(self):
        self.verify(0)

    def test_duplicate_json(self):
        self.verify(2, '{"x":1,"x":2}')

    def test_unknown_field(self):
        self.doc["typo"] = 1
        self.verify(2)

    def test_timezone(self):
        self.doc["market_timezone"] = "fake"
        self.verify(2)

    def test_share_units(self):
        self.doc["shares_millions"] = "2500"
        self.verify(1)

    def test_same_feed(self):
        self.doc["quotes"][1]["origin"] = " synthetic FEED a "
        self.verify(1)

    def test_quote_boundary(self):
        self.doc["quotes"][1]["close"] = "40.04"
        self.verify(0)
        self.doc["quotes"][1]["close"] = "40.04001"
        self.verify(1)

    def test_weight(self):
        self.doc["scenarios"][0]["weight"] = "0.5"
        self.verify(1)

    def test_stale_total(self):
        self.doc["weighted_target"] = "48"
        self.verify(1)

    def test_missing_tail(self):
        self.doc["scenarios"].pop(0)
        self.verify(2)

    def test_order(self):
        self.doc["scenarios"][0]["pe"] = "20"
        self.assertIn("computed scenario order", self.verify(1)["errors"])

    def test_nonfinite(self):
        self.doc["quotes"][0]["close"] = "NaN"
        self.verify(2)

    def test_equivalent_feed_labels(self):
        self.doc["quotes"][1]["origin"] = "Ｓynthetic feed \u200bＡ"
        self.verify(1)

    def test_invisible_difference_between_drivers(self):
        self.doc["scenarios"][-1]["driver"] = "Stable\u200b demand"
        self.verify(1)

    def test_invalid_date_does_not_echo_input(self):
        self.doc["as_of"] = "private-note"
        self.assertNotIn("private-note", json.dumps(self.verify(2)))
        self.doc["as_of"] = "2026-02-29"
        self.verify(2)

    def test_weighted_sum_uses_unrounded_targets(self):
        self.doc["scenarios"][0]["eps"] = "2.001"
        self.doc["limits"]["target_absolute"] = "0.008"
        total = next(c for c in self.verify(0)["checks"] if c.get("metric") == "weighted sensitivity")
        self.assertEqual(total["calculated"], "47.20040")

    def test_missing_source_description(self):
        self.doc["quotes"][0]["source"] = "\u200b"
        self.verify(2)
