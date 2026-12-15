# BITREV CP5 RV32I baseline for Ripes.
# 64 values use the full-student-ID dataset. Calculation uses RV32I only.
# The four masks are initialized outside the loop to stay within WebRISC-V's
# 2000-cycle execution limit; baseline and custom versions share this setup.

    .text
    .globl _start
_start:
    la      s0, in_buf
    la      s1, out_buf
    li      s2, 64
    lui     s3, 0x00FF0
    addi    s3, s3, 0x0FF
    xori    s4, s3, -1
    lui     s5, 0x0F0F1
    addi    s5, s5, -241
    xori    s6, s5, -1
    lui     s7, 0x33333
    addi    s7, s7, 0x333
    xori    s8, s7, -1
    lui     s9, 0x55555
    addi    s9, s9, 0x555
    xori    s10, s9, -1

bitrev_loop:
    lw      a0, 0(s0)
    addi    s2, s2, -1

    # Calculation region: 23 RV32I instructions, five fixed swap stages.
    # k = 16
    slli    t2, a0, 16
    srli    t3, a0, 16
    or      a0, t2, t3

    # k = 8
    and     t2, a0, s3
    slli    t2, t2, 8
    and     t3, a0, s4
    srli    t3, t3, 8
    or      a0, t2, t3

    # k = 4
    and     t2, a0, s5
    slli    t2, t2, 4
    and     t3, a0, s6
    srli    t3, t3, 4
    or      a0, t2, t3

    # k = 2
    and     t2, a0, s7
    slli    t2, t2, 2
    and     t3, a0, s8
    srli    t3, t3, 2
    or      a0, t2, t3

    # k = 1
    and     t2, a0, s9
    slli    t2, t2, 1
    and     t3, a0, s10
    srli    t3, t3, 1
    or      a0, t2, t3

    sw      a0, 0(s1)
    addi    s0, s0, 4
    addi    s1, s1, 4
    bne     s2, zero, bitrev_loop

    li      a0, 0
    li      a7, 93
    ecall

    .data
    .align  2
in_buf:
    .word   3224935177, 949851978, 3102429010, 2285861272, 3505572544, 4172248434, 201324379, 3287679578
    .word   3370457261, 3040879584, 3230862642, 1983047294, 2694234279, 2579540958, 3182278231, 2400595794
    .word   1736506308, 957736822, 840815289, 3511493762, 1984550721, 247244831, 1962250658, 3077257507
    .word   209405244, 445232200, 3268782619, 691300727, 3975684010, 2751624310, 232145191, 3155032643
    .word   4255252771, 3556059015, 3607599424, 1730480689, 3267397102, 2955437881, 3762210867, 1874688495
    .word   966126145, 4266995777, 3319667199, 2669209137, 3554766935, 1905571472, 1258935132, 545565368
    .word   2899956836, 34956059, 1902024698, 3129020057, 3266003287, 3705711857, 3673232960, 4194142725
    .word   2476512661, 3033370778, 2036681688, 3804745767, 652820216, 2092287121, 170537682, 1051080944
out_buf:
    .space  256
