# Calibration: pure RV32I, no memory access.
# Expected: a0 = 10, a2 = 15, dynamic instructions = 2 + 10*3 + 3 = 35
.globl _start
_start:
    addi a0, x0, 0
    addi a1, x0, 10
loop:
    addi a0, a0, 1
    addi a1, a1, -1
    bne  a1, x0, loop
    addi a2, a0, 5
    addi a7, x0, 93
    ecall
