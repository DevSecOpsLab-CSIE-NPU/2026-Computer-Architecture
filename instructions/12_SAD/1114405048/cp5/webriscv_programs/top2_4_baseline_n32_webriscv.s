.data
in_buf:
.word 1006810527, 343698337, -1830053232, -9343349, -1036420458, 1814927582, -648235806, 978064970
.word -1531687112, -208885384, -2087398415, 1308462901, 1388579715, -218510228, 966831609, 372316262
.word 1408014544, 927014355, -1837478083, -20031996, -262925604, -1214842103, -65763450, 165102165
.word 1245906089, 277753902, 1796094996, 1972920215, -397064826, -1191003490, -2137997323, -582170985
out_buf:
.space 128
.text
addi a0, gp, 0
addi t1, a0, 128
addi a7, gp, 128
loop:
lw a3, 0(a0)
slli a4, a3, 16
slli a5, a3, 24
srai a5, a5, 24
srai a6, a4, 24
slli a4, a3, 8
srai a2, a4, 24
srai a3, a3, 24
addi a4, a5, 0
bge a5, a6, L1
addi a4, a6, 0
L1:
addi a1, a2, 0
bge a2, a3, L2
addi a1, a3, 0
L2:
bge a6, a5, L3
addi a5, a6, 0
L3:
bge a3, a2, L4
addi a2, a3, 0
L4:
bge a5, a2, L5
addi a5, a2, 0
L5:
addi a3, a4, 0
bge a1, a4, L6
addi a3, a1, 0
L6:
bge a5, a3, L7
addi a5, a3, 0
L7:
andi a5, a5, 255
slli a5, a5, 8
bge a4, a1, L8
addi a4, a1, 0
L8:
andi a4, a4, 255
or a5, a5, a4
sw a5, 0(a7)
addi a0, a0, 4
addi a7, a7, 4
bne t1, a0, loop
