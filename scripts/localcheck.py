"""Local checks only. Never execute input, fetch URLs or print document contents."""
import argparse
import hashlib
import json
import unicodedata
from pathlib import Path, PureWindowsPath


def require(ok, message):
    if not ok:
        raise InvalidInput(message)


def fields(obj, names):
    expected = set(names.split())
    require(isinstance(obj, dict) and set(obj) == expected,
            "expected exactly " + names)
    return obj


def label(s):
    """Comparison key for identifiers only. Preserve original paths and literals."""
    value = unicodedata.normalize("NFKC", s).casefold()
    visible = "".join(c for c in value if unicodedata.category(c) != "Cf")
    return " ".join(visible.split())


def string(s):
    require(isinstance(s, str) and label(s), "non-empty text required")
    return s


def items(seq):
    require(isinstance(seq, list) and seq, "non-empty list required")
    return seq


def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON field")
        out[key] = value
    return out


def local(root, name):
    string(name)
    require(not PureWindowsPath(name).drive and "\\" not in name
            and ":" not in name and not Path(name).is_absolute()
            and ".." not in Path(name).parts, "expected relative path inside manifest folder")
    path = root
    for part in Path(name).parts:
        path /= part
        require(not path.is_symlink() and not getattr(path, 'is_junction', lambda: False)(),
                "linked path rejected")
    require(path.resolve().is_relative_to(root) and path.is_file(), "missing or outside file")
    return path


def digest(data):
    return hashlib.sha256(data).hexdigest()


class InvalidInput(ValueError):
    """A fixed diagnostic suitable for a shared log."""


def run(check):
    parser = argparse.ArgumentParser(description="Check a local UTF-8 JSON manifest without editing source files.")
    parser.add_argument("manifest", type=Path, help="path to the JSON manifest")
    args = parser.parse_args()
    try:
        path = args.manifest.resolve(strict=True)
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        errors, checks = check(path.parent, data)
        code = int(bool(errors))
        result = dict(status="FAIL" if errors else "PASS", checks=checks, errors=errors)
    except Exception as exc:
        # Avoid exporting raw paths, parser excerpts or user data to shared CI logs.
        message = str(exc) if isinstance(exc, InvalidInput) else type(exc).__name__
        result = dict(status="INVALID", error=message)
        code = 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return code
