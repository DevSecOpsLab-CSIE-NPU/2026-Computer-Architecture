.data
in_buf:
    .word 0xE9E5BC43, 0x26314C69, 0x53E7D438, 0x86845352, 0xF29036B8, 0x26EA9C76, 0x53E68B62, 0x08F2D3EA
    .word 0x2967D69C, 0xC6D4D89D, 0x883C5F86, 0xAF01E1CB, 0x16115621, 0xAAE2578C, 0x4C160E41, 0xF9125A7D
    .word 0xFFC9C709, 0x53A40C2F, 0x0EFA239C, 0x9C852980, 0x10D66001, 0x20525E51, 0x7370E5C0, 0xB06C97D1
    .word 0xA709556F, 0x320AA501, 0x92C58AF2, 0xCCEB4325, 0x989140AC, 0xBF28CEF5, 0x0A22AD32, 0xCC3E348B
    .word 0xD1ABF575, 0x6B0A4F13, 0xA379AE06, 0xEAEBC58D, 0xEE0FEF2F, 0x2594A1E9, 0xC7172FEE, 0x1BD1C780
    .word 0x2CDCD30B, 0xAF22E626, 0x5510C679, 0xE0E8FC36, 0x1FAF6B2A, 0x8B586A42, 0x5873E78D, 0x7995FAC5
    .word 0xCB8CD0DE, 0xC249649D, 0xB9DB1624, 0x7E3FCD5E, 0x57C7924E, 0xF0FF45B1, 0x54BAD70F, 0xD3422819
    .word 0x43BA96AA, 0x68384912, 0x40300373, 0xA29E699E, 0x4BA9DC84, 0xB7749441, 0xF242F48F, 0x11B71C87
out_buf:
    .zero 256

.text
.globl _start
_start:
    la      a0, in_buf
    addi    t1, a0, 256
    la      a7, out_buf
loop:
    lw      a3, 0(a0)
    slli    a4, a3, 16
    slli    a5, a3, 24
    srai    a5, a5, 24
    srai    a6, a4, 24
    slli    a4, a3, 8
    srai    a2, a4, 24
    srai    a3, a3, 24
    addi    a4, a5, 0
    bge     a5, a6, L1
    addi    a4, a6, 0
L1:
    addi    a1, a2, 0
    bge     a2, a3, L2
    addi    a1, a3, 0
L2:
    bge     a6, a5, L3
    addi    a5, a6, 0
L3:
    bge     a3, a2, L4
    addi    a2, a3, 0
L4:
    bge     a5, a2, L5
    addi    a5, a2, 0
L5:
    addi    a3, a4, 0
    bge     a1, a4, L6
    addi    a3, a1, 0
L6:
    bge     a5, a3, L7
    addi    a5, a3, 0
L7:
    andi    a5, a5, 255
    slli    a5, a5, 8
    bge     a4, a1, L8
    addi    a4, a1, 0
L8:
    andi    a4, a4, 255
    or      a5, a5, a4
    sw      a5, 0(a7)
    addi    a0, a0, 4
    addi    a7, a7, 4
    bne     t1, a0, loop
    addi    a7, x0, 93
    addi    a0, x0, 0
    ecall
