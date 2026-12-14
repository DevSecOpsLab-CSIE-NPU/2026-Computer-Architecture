addi a0, x0, 0
addi a1, x0, 10
loop:
addi a0, a0, 1
addi a1, a1, -1
bne a1, x0, loop
addi a2, a0, 5
