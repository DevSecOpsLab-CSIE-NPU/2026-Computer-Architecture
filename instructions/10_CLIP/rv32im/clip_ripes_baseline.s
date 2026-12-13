# CP5 補充：Ripes 版 CLIP Baseline（純 RV32I，用於與 WebRISC-V 同程式對照）
# 與 clip_webriscv_baseline.s 的「指令序列、指令數、暫存器相依關係」完全相同，
# 只改了 3 種位址立即值：
#   - 輸入 0x00..0x24  -> 0x200..0x224（sw 偏移量 0 -> 512 ...）
#   - in_ptr  0x00     -> 0x200（addi t1, x0, 512）
#   - out_ptr 0x40     -> 0x240（addi t2, x0, 576）
# 原因：Ripes 的指令與資料共用同一塊記憶體，程式碼從 0x0 開始。
#       若照 WebRISC-V 版寫到 0x40..0x64，第 9 次迴圈的 sw 會蓋掉位於 0x60 的 lw 指令。
# 結束方式：不加 ecall；在 Ripes 單步執行到 instrs.retired = 141 時讀取 cycles。
# 預期輸出：記憶體 0x240..0x264 = -128, -128, -127, -50, 0, 50, 126, 127, 127, 127；s0 = 124

# --- 初始化 10 筆輸入資料至 0x200..0x224 ---
addi t0, x0, -200
sw   t0, 512(x0)
addi t0, x0, -128
sw   t0, 516(x0)
addi t0, x0, -127
sw   t0, 520(x0)
addi t0, x0, -50
sw   t0, 524(x0)
addi t0, x0, 0
sw   t0, 528(x0)
addi t0, x0, 50
sw   t0, 532(x0)
addi t0, x0, 126
sw   t0, 536(x0)
addi t0, x0, 127
sw   t0, 540(x0)
addi t0, x0, 128
sw   t0, 544(x0)
addi t0, x0, 1000
sw   t0, 548(x0)

# --- 迴圈初始化 ---
addi t1, x0, 512        # in_ptr = 0x200
addi t2, x0, 576        # out_ptr = 0x240
addi t3, x0, 10         # count = 10
addi s0, x0, 0          # checksum = 0

loop:
lw   a0, 0(t1)          # 讀取輸入 rs1

# --- [計算區段：RV32I Baseline] ---
addi t4, x0, 127
bge  a0, t4, clip_max
addi t5, x0, -128
blt  a0, t5, clip_min
jal  x0, clip_done
clip_max:
addi a0, t4, 0
jal  x0, clip_done
clip_min:
addi a0, t5, 0
clip_done:
# --- [計算區段結束] ---

sw   a0, 0(t2)          # 寫入 out_buf[i]
add  s0, s0, a0         # 累加 checksum (最終應為 124)
addi t1, t1, 4
addi t2, t2, 4
addi t3, t3, -1
bne  t3, x0, loop
