#!/usr/bin/env python3
"""Generate personal CP5 CLZ input, expected output, and WebRISC-V programs."""

import random
import sys
from pathlib import Path

N = 64
WEB_N = 32


def clz(value):
    return 32 - value.bit_length() if value else 32


def web_program(words, accelerated):
    words = words[:WEB_N]
    lines = [
        ".data",
        "in_buf:",
    ]
    lines.extend(f".word {word}" for word in words)
    lines.extend(
        [
            "out_buf:",
            f".space {WEB_N * 4}",
            ".text",
            "la s0, in_buf",
            "la s1, out_buf",
            f"addi s2, zero, {WEB_N}",
            "loop:",
            "lw a0, 0(s0)",
        ]
    )

    if accelerated:
        lines.append("clz a0, a0")
    else:
        lines.extend(
            [
                "beq a0, zero, clz_zero",
                "addi t0, zero, 0",
                "srli t1, a0, 16",
                "bne t1, zero, clz_8",
                "addi t0, t0, 16",
                "slli a0, a0, 16",
                "clz_8:",
                "srli t1, a0, 24",
                "bne t1, zero, clz_4",
                "addi t0, t0, 8",
                "slli a0, a0, 8",
                "clz_4:",
                "srli t1, a0, 28",
                "bne t1, zero, clz_2",
                "addi t0, t0, 4",
                "slli a0, a0, 4",
                "clz_2:",
                "srli t1, a0, 30",
                "bne t1, zero, clz_1",
                "addi t0, t0, 2",
                "slli a0, a0, 2",
                "clz_1:",
                "srli t1, a0, 31",
                "bne t1, zero, clz_done",
                "addi t0, t0, 1",
                "clz_done:",
                "addi a0, t0, 0",
                "jal zero, clz_after",
                "clz_zero:",
                "addi a0, zero, 32",
                "clz_after:",
            ]
        )

    lines.extend(
        [
            "sw a0, 0(s1)",
            "addi s0, s0, 4",
            "addi s1, s1, 4",
            "addi s2, s2, -1",
            "bne s2, zero, loop",
        ]
    )
    return "\n".join(lines) + "\n"


def ripes_program(words):
    lines = [".data", "in_buf:"] + [f".word {word}" for word in words]
    lines.extend(["out_buf:"] + [".word 0"] * len(words))
    lines.extend(
        [
            ".text",
            "la s0, in_buf",
            "la s1, out_buf",
            f"addi s2, zero, {len(words)}",
            "loop:",
            "lw a0, 0(s0)",
            "beq a0, zero, clz_zero",
            "addi t0, zero, 0",
            "srli t1, a0, 16",
            "bne t1, zero, clz_8",
            "addi t0, t0, 16",
            "slli a0, a0, 16",
            "clz_8:",
            "srli t1, a0, 24",
            "bne t1, zero, clz_4",
            "addi t0, t0, 8",
            "slli a0, a0, 8",
            "clz_4:",
            "srli t1, a0, 28",
            "bne t1, zero, clz_2",
            "addi t0, t0, 4",
            "slli a0, a0, 4",
            "clz_2:",
            "srli t1, a0, 30",
            "bne t1, zero, clz_1",
            "addi t0, t0, 2",
            "slli a0, a0, 2",
            "clz_1:",
            "srli t1, a0, 31",
            "bne t1, zero, clz_done",
            "addi t0, t0, 1",
            "clz_done:",
            "addi a0, t0, 0",
            "jal zero, clz_after",
            "clz_zero:",
            "addi a0, zero, 32",
            "clz_after:",
            "sw a0, 0(s1)",
            "addi s0, s0, 4",
            "addi s1, s1, 4",
            "addi s2, s2, -1",
            "bne s2, zero, loop",
            "addi a7, zero, 93",
            "addi a0, zero, 0",
            "ecall",
        ]
    )
    return "\n".join(lines) + "\n"


def generate(student_id, output_dir):
    if not student_id.isdigit():
        raise ValueError("student ID must contain digits only")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(int(student_id))
    words = [rng.getrandbits(32) for _ in range(N)]

    header = [
        f"static const unsigned int in_buf[{N}] = {{",
        *[f"    0x{word:08X}u," for word in words],
        "};",
        "",
    ]
    (output_dir / f"in_buf_{student_id}.h").write_text(
        "\n".join(header), encoding="utf-8"
    )

    expected = ["index\texpected_out_buf"]
    expected.extend(
        f"{index}\t0x{clz(word):08X}" for index, word in enumerate(words)
    )
    (output_dir / f"expected_{student_id}.txt").write_text(
        "\n".join(expected) + "\n", encoding="utf-8"
    )

    for accelerated, name in (
        (False, "baseline"),
        (True, "accelerated"),
    ):
        (output_dir / f"{name}_webriscv_{student_id}.txt").write_text(
            web_program(words, accelerated), encoding="utf-8"
        )

    (output_dir / f"baseline_ripes_{student_id}.s").write_text(
        ripes_program(words), encoding="utf-8"
    )

    return words


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python gen_input.py <student_id>")
    generate(sys.argv[1], Path(__file__).resolve().parent)
    print(f"Generated CP5 CLZ data and programs for student {sys.argv[1]}.")


if __name__ == "__main__":
    main()
