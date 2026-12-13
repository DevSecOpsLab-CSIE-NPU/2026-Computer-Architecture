# Not-taken bne with NO hazard (source written two instructions earlier).
# Expected dynamic instructions: 5
.globl _start
_start:
    addi a1, x0, 0
    addi a4, x0, 3
    bne  a1, x0, skip
    addi a2, x0, 7
skip:
    addi a3, x0, 1
