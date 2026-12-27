"""Replay one failure with the real checker and a disposable copy of the fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CHECKER = ROOT / "scripts/check.py"
INPUTS = ["case.json"]
ERROR = "market cap (millions) outside tolerance"


def run(folder, expected):
    result = subprocess.run(
        [sys.executable, "-B", str(CHECKER), str(folder / "case.json")],
        capture_output=True, timeout=30, check=False,
    )
    report = json.loads(result.stdout)
    status = "FAIL" if expected else "PASS"
    if (result.returncode != expected or report["status"] != status
            or report["errors"] != ([ERROR] if expected else [])):
        raise ValueError
    print(f"    {status}  (checker exit {result.returncode})")
    return report


def replay(folder):
    for name in INPUTS:
        source = ROOT / "examples" / name
        if source.is_symlink() or not source.is_file():
            raise ValueError
        (folder / name).write_bytes(source.read_bytes())

    target = folder / "case.json"
    original = target.read_bytes()
    old, new = b'"shares_millions": "25"', b'"shares_millions": "2500"'
    if original.count(old) != 1:
        raise ValueError

    print("1. Original sample | USD 40 x 25 million shares = USD 1,000 million")
    run(folder, 0)
    print("2. Intentional error in a copy | shares_millions | 25 -> 2500, reported market cap unchanged")
    target.write_bytes(original.replace(old, new))
    failed = run(folder, 1)
    print("    " + ERROR)
    cap = next(row for row in failed["checks"] if row.get("metric") == "market cap (millions)")
    if cap["difference"] != "99000.00":
        raise ValueError
    print("    USD millions | reported 1,000 | calculated 100,000 | difference 99,000")
    print("    Check share units and the source. Arithmetic cannot validate market data.")
    print("3. Restore the original sample bytes in the copy")
    target.write_bytes(original)
    run(folder, 0)


def main():
    try:
        with tempfile.TemporaryDirectory(prefix="sample-") as scratch:
            replay(Path(scratch))
    except (OSError, ValueError, KeyError, TypeError, StopIteration, subprocess.SubprocessError):
        print("Demo stopped. Check Python, the checker and the original examples.", file=sys.stderr)
        return 2
    print("Demo OK. The middle failure was expected. Source files were left untouched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
