"""Verify the CP5 bundle and, when present or required, its Docker Release TAR."""
from pathlib import Path
import argparse
import hashlib
import re
import stat
import sys

MANIFEST = "SHA256SUMS.txt"
TAR = "webrisc-v-app.tar"
TAR_SHA = "11144b88b7a104ce04ea45ce052231ba19f4db87080714fb44ba76d83177aebb"
TAR_BYTES = 179524096
REQUIRED = {"CP5_REPORT.md", "Dockerfile",
            "www/src/functions.php", "source/implementation.diff",
            "verify_delivery.py", "inputs/in_buf_1114405029.h",
            "inputs/expected_1114405029.txt"}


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
        if key in folded or key in {MANIFEST.casefold(), TAR.casefold()}:
            raise ValueError(f"Duplicate or reserved path at line {index}: {name}")
        folded.add(key)
        entries[name] = expected
    return entries


def verify(root, require_tar=False):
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
    tar_present = TAR in actual
    if tar_present:
        actual.remove(TAR)
    if actual != entries.keys():
        raise ValueError(f"Missing: {sorted(entries.keys() - actual)}; unexpected: {sorted(actual - entries.keys())}")
    if require_tar and not tar_present:
        raise ValueError(f"Required external TAR missing: {TAR}")
    if tar_present:
        tar = root / TAR
        if tar.stat().st_size != TAR_BYTES or digest(tar) != TAR_SHA:
            raise ValueError("Release TAR size or SHA-256 does not match the original")
    for name, expected in entries.items():
        if digest(root / name) != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")
    return len(entries), tar_present


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-tar", action="store_true", help="Require and verify the external Docker TAR")
    options = parser.parse_args()
    try:
        count, tar_present = verify(Path(__file__).resolve().parent, options.require_tar)
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
    print(f"PASS: {count} bundle hashes")
    if tar_present:
        print("PASS: original Docker TAR size and SHA-256")
    else:
        print("External Docker TAR absent; bundle-only verification.")
