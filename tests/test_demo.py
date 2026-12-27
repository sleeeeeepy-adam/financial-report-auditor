"""Exercise the public demo without writing to the checkout."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DemoTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name)
        self.root = self.work / "sample project"
        self.root.mkdir()
        shutil.copyfile(ROOT / "demo.py", self.root / "demo.py")
        for name in ("examples", "scripts"):
            shutil.copytree(ROOT / name, self.root / name)

    def replay(self):
        def snapshot():
            return {p.relative_to(self.root): p.read_bytes()
                    for p in self.root.rglob("*") if p.is_file()}

        before = snapshot()
        result = subprocess.run(
            [sys.executable, "-B", str(self.root / "demo.py")], cwd=self.work,
            capture_output=True, timeout=60, check=False,
        )
        self.assertEqual(before, snapshot())
        self.assertNotIn(str(self.work).encode(), result.stdout + result.stderr)
        return result

    def test_expected_failure_and_recovery(self):
        result = self.replay()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        states = [line.strip() for line in result.stdout.splitlines() if b"checker exit" in line]
        self.assertEqual(states, [b"PASS  (checker exit 0)", b"FAIL  (checker exit 1)",
                                  b"PASS  (checker exit 0)"])
        self.assertIn(b"market cap (millions) outside tolerance", result.stdout)

    def test_bad_fixture_stops_demo_without_printing_input(self):
        (self.root / "examples" / "case.json").write_bytes(b"fixture-marker")
        result = self.replay()
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(b"fixture-marker", result.stdout + result.stderr)
        self.assertNotIn(b"Demo OK", result.stdout)
