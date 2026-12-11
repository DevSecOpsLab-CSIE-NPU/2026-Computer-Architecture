# Not-taken bne immediately after the instruction that writes its source (RAW hazard).
# Expected dynamic instructions: 4
.globl _start
_start:
    addi a1, x0, 0
    bne  a1, x0, skip
    addi a2, x0, 7
skip:
    addi a3, x0, 1
