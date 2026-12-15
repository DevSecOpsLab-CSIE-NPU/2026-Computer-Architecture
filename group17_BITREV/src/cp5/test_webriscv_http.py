#!/usr/bin/env python3
"""Run a BITREV CP5 source through a local WebRISC-V Docker instance."""

from __future__ import annotations

import re
import sys
import os
from html.parser import HTMLParser
from pathlib import Path
from http.cookiejar import CookieJar
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener


class PipeRows(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.active = False
        self.depth = 0
        self.rows: list[list[str]] = []
        self.row: list[str] | None = None
        self.cell: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "table" and attributes.get("id") == "simplePipeTable":
            self.active = True
            self.depth = 1
        elif self.active and tag == "table":
            self.depth += 1
        elif self.active and tag == "tr":
            self.row = []
        elif self.active and tag in ("td", "th"):
            self.cell = []

    def handle_data(self, data: str) -> None:
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if not self.active:
            return
        if tag in ("td", "th") and self.cell is not None:
            self.row.append("".join(self.cell).strip())
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        elif tag == "table":
            self.depth -= 1
            if self.depth == 0:
                self.active = False


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("usage: test_webriscv_http.py <assembly-file> <name> <expected-file>")
    assembly = Path(sys.argv[1]).read_text(encoding="utf-8")
    program_name = sys.argv[2]
    expected_file = Path(sys.argv[3]).read_text(encoding="utf-8")
    expected = [int(value, 16) for value in re.findall(
        r"^\d+\s+0x[0-9A-Fa-f]{8}\s+0x([0-9A-Fa-f]{8})$", expected_file, re.M
    )]

    base = "http://localhost:8080"
    opener = build_opener(HTTPCookieProcessor(CookieJar()))

    def get(path: str) -> str:
        with opener.open(base + path, timeout=60) as response:
            return response.read().decode("utf-8", errors="replace")

    def post(path: str, fields: dict[str, str]) -> str:
        request = Request(
            base + path,
            data=urlencode(fields).encode(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        with opener.open(request, timeout=60) as response:
            return response.read().decode("utf-8", errors="replace")

    get("/")
    post("/src/header.php", {"btnArch": "Select", "selectArch": "rv32im"})
    post("/src/header.php", {"btnForwarding": "Select", "selectForwarding": "forwarding_true"})
    post("/src/header.php", {"btnBranchRes": "Select", "selectBranchRes": "flush"})
    assembled = post("/src/assembler.php", {"asmName": program_name, "codice": assembly})
    if "ERROR:" in assembled or "Instruction not decodable" in assembled:
        raise SystemExit("WebRISC-V rejected assembly; inspect assembler response")

    get("/src/executeStep.php?agg=return")
    get("/src/executeAll.php")
    panel = get("/src/leftPanel.php")
    completed = re.search(r"EXECUTION COMPLETED IN\s*<br>\s*(\d+)\s*CLOCK CYCLES", panel, re.I)
    if completed is None:
        raise SystemExit("WebRISC-V did not report completed execution")
    cycles = int(completed.group(1))

    # With 64 vectors the full HTML pipeline table is very large. The loop has
    # a fixed trip count and no data-dependent control flow, so its dynamic
    # retired count can be derived exactly from the expanded assembly.
    lines = [line.split("#", 1)[0].strip() for line in assembly.splitlines()]
    lines = [line for line in lines if line]
    loop_start = lines.index("bitrev_loop:") + 1
    loop_stop = lines.index("done:")
    text_start = lines.index(".text") + 1
    data_start = lines.index(".data")

    def instruction_count(code: list[str]) -> int:
        count = 0
        for line in code:
            if line.endswith(":") or line.startswith("."):
                continue
            mnemonic = line.split()[0]
            count += 2 if mnemonic == "la" else 1
        return count

    setup_count = instruction_count(lines[text_start:loop_start - 1])
    loop_count = instruction_count(lines[loop_start:loop_stop])
    finish_count = instruction_count(lines[loop_stop + 1:data_start])
    retired_from_program = setup_count + 64 * loop_count + finish_count

    parsed = PipeRows()
    retired = retired_from_program
    final_w = None
    if os.environ.get("CP5_SKIP_PIPE_TABLE") != "1":
        pipe_html = get("/src/pipeTable.php")
        parsed.feed(pipe_html)
        data_rows = [row for row in parsed.rows if row and row[0] != "Instruction"]
        retired_rows = [row for row in data_rows if "W" in row[1:]]
        retired = len(retired_rows)
        final_w = max(
            (column for row in retired_rows for column, stage in enumerate(row[1:], start=1) if stage == "W"),
            default=0,
        )
        if final_w != cycles:
            raise SystemExit(f"final W column {final_w} != completion cycles {cycles}")
        if retired != retired_from_program:
            raise SystemExit(f"W-row count {retired} != dynamic count {retired_from_program}")

    # This source's .data section starts at 1028 in WebRISC-V 1.8.6:
    # .align 2 advances the initial 1024-byte data cursor to 1028.
    # Sixty-four input words take 256 bytes; out_buf starts at 1284.
    memory = ""
    matches: list[tuple[str, str]] = []
    for first, last in ((1536, 1284), (1284, 1536)):
        memory = post("/src/leftPanel.php?dst=dati&tipo=wserie", {"parola1": str(first), "parola2": str(last)})
        matches = re.findall(
            r"<td width=\"40\"[^>]*>(-?\d+)</td>.*?<td width=\"30\"[^>]*>(\d+)</td>", memory, re.S
        )
        if matches:
            break
    outputs_by_address = {int(address): int(value) & 0xFFFFFFFF for value, address in matches}
    outputs = [outputs_by_address.get(address, -1) for address in range(1284, 1540, 4)]
    if outputs != expected:
        raise SystemExit(f"out_buf mismatch: actual={outputs!r}, expected={expected!r}")

    print(f"name={program_name}")
    print(f"cycles={cycles}; final_W={final_w if final_w is not None else 'GUI check required'}")
    print(f"instrs.retired={retired}; CPI={cycles / retired:.9f}; IPC={retired / cycles:.9f}")
    print(f"out_buf={len(outputs)}/{len(expected)} PASS")
    if parsed.rows:
        print("first 10 cycle pipeline excerpt:")
        for row in parsed.rows[:12]:
            print(" | ".join(row[:11]))


if __name__ == "__main__":
    main()
