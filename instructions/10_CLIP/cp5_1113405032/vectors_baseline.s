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
addi t0, x0, 127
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
add  a0, a0, t2
sw   a0, 0(s1)
addi s0, s0, 4
addi s1, s1, 4
addi s2, s2, -1
bne  s2, x0, loop
