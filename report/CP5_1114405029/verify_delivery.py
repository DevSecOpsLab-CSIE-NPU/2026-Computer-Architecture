"""Verify the complete CP5 delivery, including the original Docker Release asset."""
from pathlib import Path
import hashlib
import re
import stat
import sys

MANIFEST = "SHA256SUMS.txt"
TAR = "webrisc-v-app.tar"
TAR_SHA = "11144b88b7a104ce04ea45ce052231ba19f4db87080714fb44ba76d83177aebb"
TAR_BYTES = 179524096
REQUIRED = {"CP5_REPORT.md", "AI_USAGE_LOG.md", "Dockerfile",
            "www/src/functions.php", "source/implementation.diff", TAR}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def regular(path):
    info = path.lstat()
    return not stat.S_ISLNK(info.st_mode) and not (
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    )


def read_manifest(path):
    entries = {}
    folded = set()
    for index, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        match = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
        if not match:
            raise ValueError(f"Invalid manifest entry at line {index}")
        expected, name = match.groups()
        parts = name.split("/")
        if any(part in ("", ".", "..") or part.endswith((" ", ".")) or
               re.search(r'[\\:<>|?*"\x00-\x1f]', part) or
               re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", part)
               for part in parts):
            raise ValueError(f"Invalid relative path at line {index}: {name}")
        key = name.casefold()
        if key in folded or key == MANIFEST.casefold():
            raise ValueError(f"Duplicate or self-reference at line {index}: {name}")
        folded.add(key)
        entries[name] = expected
    return entries


def verify(root):
    manifest = root / MANIFEST
    if not regular(manifest) or not manifest.is_file():
        raise ValueError("Manifest must be a regular file")
    entries = read_manifest(manifest)
    if not REQUIRED <= entries.keys():
        raise ValueError(f"Required manifest entries missing: {sorted(REQUIRED - entries.keys())}")
    actual = set()
    for path in root.rglob("*"):
        if not regular(path):
            raise ValueError(f"Symlink or reparse point in payload: {path.relative_to(root)}")
        if path.is_file() and path != manifest:
            actual.add(path.relative_to(root).as_posix())
    if actual != entries.keys():
        raise ValueError(f"Missing: {sorted(entries.keys() - actual)}; unexpected: {sorted(actual - entries.keys())}")
    if entries[TAR] != TAR_SHA or (root / TAR).stat().st_size != TAR_BYTES:
        raise ValueError("Release TAR size or manifest digest does not match the original")
    for name, expected in entries.items():
        if digest(root / name) != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")
    return len(entries)


if __name__ == "__main__":
    try:
        count = verify(Path(__file__).resolve().parent)
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
    print(f"PASS: {count} payload hashes; {count + 1} files including the manifest.")
