.data
in_buf:
.word -370820029, 640765033, 1407702072, -2038148270, -225429832, 652909686, 1407617890, 150131690
.word 694671004, -959129443, -2009309306, -1358831157, 370234913, -1428007028, 1276513857, -116237699
.word -3553527, 1403259951, 251274140, -1668994688, 282484737, 542269009, 1936778688, -1335060527
.word -1492560529, 839558401, -1832547598, -856997083, -1735311188, -1087844619, 170044722, -868338549
out_buf:
.zero 128
.text
.globl _start
_start:
la a0, in_buf
addi t1, a0, 128
la a7, out_buf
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
