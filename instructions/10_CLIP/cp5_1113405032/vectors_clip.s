.data
in_buf:
.word 200, -200, 50, 127, 128, -128, -129, 0
.word 2147483647, -2147483648
out_buf:
.space 40
.text
la   s0, in_buf
la   s1, out_buf
addi s2, x0, 10
loop:
lw   a0, 0(s0)
clip a0, a0
sw   a0, 0(s1)
addi s0, s0, 4
addi s1, s1, 4
addi s2, s2, -1
bne  s2, x0, loop
