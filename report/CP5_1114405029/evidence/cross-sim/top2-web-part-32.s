.data
    .word -1175267316
    .word 1170325664
    .word 505428228
    .word -131841225
    .word 1604228662
    .word 263822943
    .word -1203547312
    .word 879580004
    .word -2006201040
    .word -1147065153
    .word -456393913
    .word -1904708931
    .word 516004553
    .word -487594361
    .word 36784490
    .word -1637556458
    .word -2138703598
    .word 391810099
    .word 902502912
    .word -16393763
    .word 1237151803
    .word 1408523280
    .word -2137823713
    .word 1541171915
    .word 1056180397
    .word -1988495365
    .word 1106602980
    .word -120428514
    .word -1164793099
    .word 784322913
    .word 630719956
    .word 551688512
    .word 39580556
    .word 461467837
    .word -1796269389
    .word -779287424
    .word -1762276766
    .word 1494876540
    .word -41295106
    .word -438922817
    .word -256225204
    .word 1924226300
    .word 2106110955
    .word -703275373
    .word 1070428887
    .word 1753543580
    .word 1167093943
    .word 1874760110
    .word -252871567
    .word -1003583491
    .word 588350609
    .word -1100057796
    .word -1770170166
    .word 676570861
    .word 469595791
    .word 673193882
    .word 441769718
    .word -2056067480
    .word -734022219
    .word -835805547
    .word 327679879
    .word 1155712075
    .word 1612811013
    .word 195295306
.space 256
.text
    addi a0, x0, 1152
    addi t1, x0, 1280
    addi a7, x0, 1408
pc_14:
    lw a3, 0(a0)
pc_18:
    slli a4, a3, 16
pc_1c:
    slli a5, a3, 24
pc_20:
    srai a5, a5, 24
pc_24:
    srai a6, a4, 24
pc_28:
    slli a4, a3, 8
pc_2c:
    srai a2, a4, 24
pc_30:
    srai a3, a3, 24
pc_34:
    addi a4, a5, 0
pc_38:
    bge a5, a6, pc_40
pc_3c:
    addi a4, a6, 0
pc_40:
    addi a1, a2, 0
pc_44:
    bge a2, a3, pc_4c
pc_48:
    addi a1, a3, 0
pc_4c:
    bge a6, a5, pc_54
pc_50:
    addi a5, a6, 0
pc_54:
    bge a3, a2, pc_5c
pc_58:
    addi a2, a3, 0
pc_5c:
    bge a5, a2, pc_64
pc_60:
    addi a5, a2, 0
pc_64:
    addi a3, a4, 0
pc_68:
    bge a1, a4, pc_70
pc_6c:
    addi a3, a1, 0
pc_70:
    bge a5, a3, pc_78
pc_74:
    addi a5, a3, 0
pc_78:
    andi a5, a5, 255
pc_7c:
    slli a5, a5, 8
pc_80:
    bge a4, a1, pc_88
pc_84:
    addi a4, a1, 0
pc_88:
    andi a4, a4, 255
pc_8c:
    or a5, a5, a4
pc_90:
    sw a5, 0(a7)
pc_94:
    addi a0, a0, 4
pc_98:
    addi a7, a7, 4
pc_9c:
    bne t1, a0, pc_14
