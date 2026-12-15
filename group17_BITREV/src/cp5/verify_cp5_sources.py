#!/usr/bin/env python3
"""Check CP5 assembly data and confirm only the loop calculation differs."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).parent


def words_between(path: Path, start_label: str, end_label: str) -> list[int]:
    text = path.read_text(encoding="utf-8").split(start_label + ":", 1)[1]
    text = text.split(end_label + ":", 1)[0]
    values: list[int] = []
    for line in text.splitlines():
        match = re.match(r"\s*\.word\s+(.+)", line)
        if match:
            values.extend(int(value.strip(), 0) for value in match.group(1).split(","))
    return values


def normalized_lines(path: Path) -> list[str]:
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        code = line.split("#", 1)[0].strip()
        if code:
            lines.append(code)
    return lines


def main() -> None:
    header = (ROOT / "in_buf_1114405042.h").read_text(encoding="utf-8")
    inputs = [int(value, 16) for value in re.findall(r"0x([0-9A-Fa-f]{8})u", header)]
    expected_text = (ROOT / "expected_1114405042.txt").read_text(encoding="utf-8")
    expected = [
        int(match.group(1), 16)
        for line in expected_text.splitlines()
        if (match := re.match(r"\d+\s+0x[0-9A-Fa-f]{8}\s+0x([0-9A-Fa-f]{8})", line))
    ]
    if len(inputs) != 64 or len(expected) != 64:
        raise SystemExit(f"expected 64 vectors, found {len(inputs)} inputs / {len(expected)} outputs")

    for filename in ("ripes_baseline.S", "webriscv_baseline.S", "webriscv_bitrev.S"):
        actual = words_between(ROOT / filename, "in_buf", "out_buf")
        if actual != inputs:
            raise SystemExit(f"{filename}: in_buf differs from generated header")
    verify_file = ROOT / "ripes_verify.S"
    actual = words_between(verify_file, "in_buf", "expected_buf")
    if actual != inputs:
        raise SystemExit("ripes_verify.S: in_buf differs from generated header")

    verify_expected = words_between(verify_file, "expected_buf", "out_buf")
    if verify_expected != expected:
        raise SystemExit("ripes_verify.S: expected_buf differs from golden output")

    ripes = normalized_lines(ROOT / "ripes_baseline.S")
    baseline = normalized_lines(ROOT / "webriscv_baseline.S")
    accelerated = normalized_lines(ROOT / "webriscv_bitrev.S")

    ripes_loop = ripes[ripes.index("bitrev_loop:") + 1:ripes.index("li      a0, 0")]
    web_baseline_loop = baseline[baseline.index("bitrev_loop:") + 1:baseline.index("done:")]
    if ripes_loop != web_baseline_loop:
        raise SystemExit("Ripes and Web baseline loop bodies differ")

    count_update = "addi    s2, s2, -1"
    store = "sw      a0, 0(s1)"

    def split_program(lines: list[str]):
        start = lines.index(count_update) + 1
        end = lines.index(store)
        done = lines.index("done:")
        data = lines.index(".data")
        return lines[:start], lines[start:end], lines[end:done], lines[data:]

    base_prefix, base_compute, base_suffix, base_data = split_program(baseline)
    custom_prefix, custom_compute, custom_suffix, custom_data = split_program(accelerated)
    if base_prefix != custom_prefix or base_suffix != custom_suffix or base_data != custom_data:
        raise SystemExit("Web baseline and accelerated program differ outside calculation region")
    if len(base_compute) != 23 or len(custom_compute) != 1:
        raise SystemExit(f"calculation region sizes are {len(base_compute)} and {len(custom_compute)}")

    print("CP5 source check: 64 input words match; 64 golden words match Ripes harness.")
    print("Ripes and Web baseline loop bodies are identical.")
    print("Web versions are identical outside calculation: 23 RV32I instructions -> 1 BITREV instruction.")


if __name__ == "__main__":
    main()
