.data
in_buf:
.word 1629493744
.word 1604283302
.word 4270923436
.word 2755498484
.word 3276131346
.word 520319297
.word 446951500
.word 2721473769
.word 3869908418
.word 2985359318
.word 2576572243
.word 252333742
.word 3900497463
.word 3100095601
.word 2999908816
.word 3213030614
.word 975378648
.word 3393142826
.word 2880705482
.word 1534306351
.word 262030165
.word 349028924
.word 1330346059
.word 3130191839
.word 3452130081
.word 3699534828
.word 2727368618
.word 3949491327
.word 930938760
.word 1515982928
.word 2297447218
.word 3588563353
.word 1853041718
.word 2613130074
.word 191929162
.word 1079129723
.word 124052065
.word 1666471227
.word 3008651951
.word 831018632
.word 63613683
.word 1260203839
.word 2653734100
.word 525483470
.word 317325446
.word 4182510683
.word 2659643425
.word 1676334163
.word 1645418317
.word 2115054606
.word 4202468104
.word 503916306
.word 116235788
.word 3256419509
.word 2033249949
.word 3626465953
.word 2199545235
.word 2664312661
.word 4197616706
.word 2062408923
.word 2866933845
.word 2541016261
.word 530247269
.word 3798542731
out_buf:
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.word 0
.text
la s0, in_buf
la s1, out_buf
addi s2, zero, 64
loop:
lw a0, 0(s0)
beq a0, zero, clz_zero
addi t0, zero, 0
srli t1, a0, 16
bne t1, zero, clz_8
addi t0, t0, 16
slli a0, a0, 16
clz_8:
srli t1, a0, 24
bne t1, zero, clz_4
addi t0, t0, 8
slli a0, a0, 8
clz_4:
srli t1, a0, 28
bne t1, zero, clz_2
addi t0, t0, 4
slli a0, a0, 4
clz_2:
srli t1, a0, 30
bne t1, zero, clz_1
addi t0, t0, 2
slli a0, a0, 2
clz_1:
srli t1, a0, 31
bne t1, zero, clz_done
addi t0, t0, 1
clz_done:
addi a0, t0, 0
jal zero, clz_after
clz_zero:
addi a0, zero, 32
clz_after:
sw a0, 0(s1)
addi s0, s0, 4
addi s1, s1, 4
addi s2, s2, -1
bne s2, zero, loop
addi a7, zero, 93
addi a0, zero, 0
ecall
