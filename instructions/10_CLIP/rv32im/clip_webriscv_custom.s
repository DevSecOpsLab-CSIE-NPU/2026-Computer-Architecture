# CP5 第 2 段：WebRISC-V 自訂指令版 (使用 clip rd, rs1，無 ecall)
# 程式主體與 clip_webriscv_baseline.s 完全相同，僅替換迴圈內計算區段
# 輸入存放於 Static Data 記憶體 1024..1060 (0x400..0x424)
# 輸出存放於 Static Data 記憶體 1088..1124 (0x440..0x464)
# 預期輸出: -128, -128, -127, -50, 0, 50, 126, 127, 127, 127 (總和 s0 = 124)

# --- 初始化 10 筆輸入資料至 1024..1060 (0x400..0x424) ---
addi t0, x0, -200
sw   t0, 1024(x0)
addi t0, x0, -128
sw   t0, 1028(x0)
addi t0, x0, -127
sw   t0, 1032(x0)
addi t0, x0, -50
sw   t0, 1036(x0)
addi t0, x0, 0
sw   t0, 1040(x0)
addi t0, x0, 50
sw   t0, 1044(x0)
addi t0, x0, 126
sw   t0, 1048(x0)
addi t0, x0, 127
sw   t0, 1052(x0)
addi t0, x0, 128
sw   t0, 1056(x0)
addi t0, x0, 1000
sw   t0, 1060(x0)

# --- 迴圈初始化（與 Baseline 完全相同）---
addi t1, x0, 1024       # in_ptr  = 1024 (0x400)
addi t2, x0, 1088       # out_ptr = 1088 (0x440)
addi t3, x0, 10         # count = 10
addi s0, x0, 0          # checksum = 0

loop:
lw   a0, 0(t1)          # 讀取輸入 rs1

# --- [計算區段：Custom CLIP 指令] ---
clip a0, a0
# --- [計算區段結束] ---

sw   a0, 0(t2)          # 寫入 out_buf[i]
add  s0, s0, a0         # 累加 checksum (最終應為 124)
addi t1, t1, 4
addi t2, t2, 4
addi t3, t3, -1
bne  t3, x0, loop
