#!/usr/bin/env python3
"""執行 RV32I ELF 並預測 Ripes 5 級流水線（有 forwarding）的週期數，用來核對 Ripes 實測值。
週期 = 指令數 + 4（填滿流水線）+ load-use 次數 + 2 × 跳轉次數（分支在 EX 判定）+ 2（有 ecall 時）
已用課程 CALIBRATION.md 的 4 個數據驗證。這是預測，報告的數字要以 Ripes 實測為準。
用法：python3 ripes_predict.py <程式.elf> [結束的PC] [expected.txt out_buf位址]
"""
import struct
import sys

b = open(sys.argv[1], "rb").read()
entry, phoff = struct.unpack_from("<II", b, 24)
mem = {}
for i in range(struct.unpack_from("<H", b, 44)[0]):
    t, off, va, _, fs, _, _, _ = struct.unpack_from("<8I", b, phoff + 32 * i)
    if t == 1:
        mem.update({va + k: b[off + k] for k in range(fs)})
M = 0xFFFFFFFF
sx = lambda v, n: (v & ((1 << n) - 1)) - ((v >> (n - 1) & 1) << n)
rd_ = lambda a, n: sum(mem.get(a + k, 0) << (8 * k) for k in range(n))
stop = int(sys.argv[2], 0) if len(sys.argv) > 2 else None
x, pc, n, lu, taken, prev, ecall = [0] * 32, entry, 0, 0, 0, None, 0
while pc != stop:
    w = rd_(pc, 4)
    if not w:
        break
    op, rd, f3, r1, r2, f7 = w & 127, w >> 7 & 31, w >> 12 & 7, w >> 15 & 31, w >> 20 & 31, w >> 25
    A, B, I, nx, v = x[r1], x[r2], sx(w >> 20, 12), pc + 4, None
    uses = {0x33: (r1, r2), 0x63: (r1, r2), 0x23: (r1, r2), 0x13: (r1,), 0x03: (r1,), 0x67: (r1,)}.get(op, ())
    lu += prev is not None and prev != 0 and prev in uses
    prev = None
    n += 1
    if op in (0x33, 0x13):
        S = B if op == 0x33 else I & M
        sh = S & 31
        sub = f7 == 0x20
        v = [(A - S if sub and op == 0x33 else A + S), A << sh, sx(A, 32) < sx(S, 32), A < S, A ^ S,
             sx(A, 32) >> sh if sub else A >> sh, A | S, A & S][f3]
    elif op == 0x37: v = w & 0xFFFFF000
    elif op == 0x17: v = pc + (w & 0xFFFFF000)
    elif op == 0x03:
        k = 1 << (f3 & 3); v = rd_((A + I) & M, k); v = v if f3 & 4 else sx(v, 8 * k); prev = rd
    elif op == 0x23:
        a = (A + sx((f7 << 5) | rd, 12)) & M
        for k in range(1 << f3): mem[a + k] = B >> (8 * k) & 255
    elif op == 0x63:
        o = sx((w >> 31) << 12 | (w >> 7 & 1) << 11 | (w >> 25 & 63) << 5 | (w >> 8 & 15) << 1, 13)
        c = [A == B, A != B, 0, 0, sx(A, 32) < sx(B, 32), sx(A, 32) >= sx(B, 32), A < B, A >= B][f3]
        if c: nx, taken = pc + o, taken + 1
    elif op == 0x6F:
        o = sx((w >> 31) << 20 | (w >> 12 & 255) << 12 | (w >> 20 & 1) << 11 | (w >> 21 & 1023) << 1, 21); v = nx; nx = pc + o; taken += 1
    elif op == 0x67: v = nx; nx = (A + I) & M & ~1; taken += 1
    elif op == 0x73:
        ecall = 2
        break
    else: sys.exit(f"未支援的指令 {w:08x} @ {pc:x}")
    if v is not None and rd: x[rd] = int(v) & M
    pc = nx
cyc = n + 4 + lu + 2 * taken + ecall
print(f"instrs={n} cycles={cyc} CPI={cyc / n:.4f} IPC={n / cyc:.4f} (load-use {lu}, 跳轉 {taken})")
if len(sys.argv) > 4:
    want = [int(l.split()[-1], 16) for l in open(sys.argv[3], encoding="utf-8").read().splitlines()[1:]]
    got = [rd_(int(sys.argv[4], 0) + 4 * i, 4) for i in range(len(want))]
    print(f"out_buf {sum(a == c for a, c in zip(want, got))}/{len(want)} 正確；[0..7] =", " ".join(f"{g:08X}" for g in got[:8]), f"[63] = {got[63]:08X}")
