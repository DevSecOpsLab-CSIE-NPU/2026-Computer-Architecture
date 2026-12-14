#!/usr/bin/env python3
"""產生 CP5 的組合語言與 CLIP 的預期輸出。用法：python3 make_programs.py <學號>

baseline 與 clip 版的主體完全相同，只有迴圈中「計算」那一段不同：
  baseline：本組 CP2 的 clip_slt_mask（無分支，12 條；neg 寫成 sub、li 寫成 addi）
            WebRISC-V 沒有 neg，且會把 li t0, -128 展開成 11 條，所以直接寫真正的指令
  clip    ：自訂指令 clip a0, a0（1 條）
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sid = sys.argv[1]
words = [int(w, 16) for w in re.findall(r"0x([0-9A-F]{8})u", (ROOT / f"ripes/in_buf_{sid}.h").read_text(encoding="utf-8"))]
assert len(words) == 64

BASELINE = """addi t0, x0, 127
slt  t1, t0, a0
sub  t1, x0, t1
sub  t2, t0, a0
and  t2, t2, t1
add  a0, a0, t2
addi t0, x0, -128
slt  t1, a0, t0
sub  t1, x0, t1
sub  t2, t0, a0
and  t2, t2, t1
add  a0, a0, t2"""


def signed(w):
    return w - (1 << 32) if w >> 31 else w


def program(kernel, data):
    rows = "\n".join(".word " + ", ".join(str(signed(w)) for w in data[i:i + 8]) for i in range(0, len(data), 8))
    return f""".data
in_buf:
{rows}
out_buf:
.space {4 * len(data)}
.text
la   s0, in_buf
la   s1, out_buf
addi s2, x0, {len(data)}
loop:
lw   a0, 0(s0)
{kernel}
sw   a0, 0(s1)
addi s0, s0, 4
addi s1, s1, 4
addi s2, s2, -1
bne  s2, x0, loop
"""


def write(path, text):
    (ROOT / path).write_text(text, encoding="utf-8", newline="\n")


def expected(data):
    rows = []
    for i, w in enumerate(data):
        y = min(max(signed(w), -128), 127)
        rows.append(f"{i}\t0x{w:08X}\t{y}\t0x{y & 0xFFFFFFFF:08X}")
    return "index\tin_buf\tclip_dec\tclip_hex\n" + "\n".join(rows) + "\n"


write(f"webriscv/baseline_{sid}.s", program(BASELINE, words))
# Ripes 不支援 .space，改用等量的 0；.text 內容相同
zeros = "\n".join([".word " + ", ".join(["0"] * 8)] * 8)
write(f"webriscv/baseline_ripes_{sid}.s", program(BASELINE, words).replace(".space 256", zeros))
write(f"webriscv/clip_{sid}.s", program("clip a0, a0", words))
write(f"webriscv/expected_clip_{sid}.txt", expected(words))

# CP3 的 10 筆邊界測資：學號產生的隨機數幾乎都會飽和，用這組補測「範圍內」與邊界
vec = [v & 0xFFFFFFFF for v in (200, -200, 50, 127, 128, -128, -129, 0, 2**31 - 1, -2**31)]
write("webriscv/vectors_baseline.s", program(BASELINE, vec))
write("webriscv/vectors_clip.s", program("clip a0, a0", vec))
write("webriscv/expected_vectors.txt", expected(vec))
n = sum(-128 <= signed(w) <= 127 for w in words)
print(f"64 筆輸入：範圍內 {n}、上飽和 {sum(signed(w) > 127 for w in words)}、下飽和 {sum(signed(w) < -128 for w in words)}")
