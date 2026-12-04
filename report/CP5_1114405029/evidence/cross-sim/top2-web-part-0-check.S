.option norvc
.text
.global _start
_start:
    addi a0, x0, 1024
    addi t1, x0, 1152
    addi a7, x0, 1280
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
addi a7,x0,93
addi a0,x0,0
ecall
