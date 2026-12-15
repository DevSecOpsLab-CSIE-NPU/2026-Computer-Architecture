.data
in_buf:
    .word -1048156221
    .word -747500251
    .word -2076801023
    .word -4925507
    .word -833740645
    .word 2005762855
    .word -223728243
    .word -1508053031
    .word 1751012958
    .word -1882834523
    .word 707657634
    .word -145829286
    .word 717605961
    .word 1139662063
    .word 352832070
    .word 1068293054
    .word -540267601
    .word -588475136
    .word 1134333449
    .word 391631208
    .word -1572753769
    .word 1013417770
    .word -920870257
    .word 2054879273
    .word -548374500
    .word -1716630576
    .word -880132986
    .word -181505635
    .word 1377908378
    .word 108585972
    .word -585288648
    .word 1814663346
    .word -88039175
    .word -1871418573
    .word 693301692
    .word 1169128551
    .word -467618321
    .word 681170704
    .word 384163763
    .word -619722511
    .word -635023719
    .word -186115445
    .word 8256885
    .word -1938439581
    .word 586220094
    .word 1601663062
    .word 1743977006
    .word -519029452
    .word 1765807623
    .word -1361000502
    .word -1855853214
    .word -695579542
    .word 1900708576
    .word -1188855184
    .word 342538216
    .word -2074182763
    .word -1978486586
    .word -665040712
    .word -2040984518
    .word 954745280
    .word -1023349354
    .word -385240057
    .word -1894318298
    .word -1989126246
out_buf:
    .space 256

.text
    lui a0, 0
    addi a0, a0, 1024
    lui a7, 0
    addi t1, a0, 256
    addi a7, a7, 1280

loop:
    lw a3, 0(a0)
    slli a4, a3, 16
    slli a5, a3, 24
    srai a5, a5, 24
    srai a6, a4, 24
    slli a4, a3, 8
    srai a2, a4, 24
    srai a3, a3, 24

    mv a4, a5
    bge a5, a6, L1
    mv a4, a6
L1:
    mv a1, a2
    bge a2, a3, L2
    mv a1, a3
L2:
    bge a6, a5, L3
    mv a5, a6
L3:
    bge a3, a2, L4
    mv a2, a3
L4:
    bge a5, a2, L5
    mv a5, a2
L5:
    mv a3, a4
    bge a1, a4, L6
    mv a3, a1
L6:
    bge a5, a3, L7
    mv a5, a3
L7:
    andi a5, a5, 255
    slli a5, a5, 8
    bge a4, a1, L8
    mv a4, a1
L8:
    andi a4, a4, 255
    or a5, a5, a4
    sw a5, 0(a7)
    addi a0, a0, 4
    addi a7, a7, 4
    bne t1, a0, loop
