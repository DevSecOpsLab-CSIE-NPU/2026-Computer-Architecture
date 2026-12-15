#!/usr/bin/env python3
"""Generate the BITREV R-type field diagram from the current teacher allocation."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


FIELDS = [
    ("funct7", 7, "0000001", "#f88383"),
    ("rs2", 5, "00000 (x0)", "#6bb6ea"),
    ("rs1", 5, "{rs1}", "#fca943"),
    ("funct3", 3, "001", "#fbd03a"),
    ("rd", 5, "{rd}", "#5fd378"),
    ("opcode", 7, "0001011 (0x0B)", "#ad90ef"),
]

EXAMPLES = [
    ("Example 1 (Boundary Value): bitrev a0, a0", "0x0205150B", "01010 (a0)", "01010 (a0)"),
    ("Example 2: bitrev t0, a1", "0x0205928B", "01011 (a1)", "00101 (t0)"),
    ("Example 3: bitrev s1, s2", "0x0209148B", "10010 (s2)", "01001 (s1)"),
]


def main() -> None:
    output = Path(__file__).resolve().parents[1] / "figures" / "cp3_encoding_fields.png"
    output.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(3, 1, figsize=(16, 10), constrained_layout=True)
    for ax, (title, machine_code, rs1_value, rd_value) in zip(axes, EXAMPLES):
        ax.set_xlim(0, 32)
        ax.set_ylim(-0.2, 1.45)
        ax.axis("off")
        ax.set_title(f"{title}  |  Machine Code: {machine_code}", loc="left", fontsize=16, weight="bold", pad=10)

        x = 0
        for field, width, value_template, color in FIELDS:
            value = value_template.format(rs1=rs1_value, rd=rd_value)
            ax.add_patch(Rectangle((x, 0.25), width, 0.72, facecolor=color, edgecolor="#222222", linewidth=1.5))
            ax.text(x + width / 2, 1.18, f"[{31 - x}:{32 - x - width}]", ha="center", va="center", fontsize=10)
            ax.text(x + width / 2, 0.73, f"{field}\n{value}", ha="center", va="center", fontsize=11, weight="bold")
            x += width

        ax.plot([0, 32], [0.12, 0.12], color="#9ca3af", linewidth=1)
        for bit_position, label in zip([0, 7, 12, 17, 20, 25, 32], ["32", "25", "20", "15", "12", "7", "0"]):
            ax.plot([bit_position, bit_position], [0.08, 0.16], color="#6b7280", linewidth=1)
            ax.text(bit_position, -0.015, label, ha="center", va="top", fontsize=10, color="#4b5563")

    fig.text(0.5, 0.005, "BITREV allocation: funct7=0000001, funct3=001, rs2=x0, opcode=custom-0 (0001011)",
             ha="center", fontsize=11, color="#374151")
    fig.savefig(output, dpi=180, bbox_inches="tight", facecolor="white")
    print(output)


if __name__ == "__main__":
    main()
