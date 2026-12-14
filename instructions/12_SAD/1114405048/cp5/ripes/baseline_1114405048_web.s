.data
in_buf:
    .word 0x3C02B59F, 0x147C6BA1, 0x92EB9A90, 0xFF716E8B, 0xC2397A96, 0x6C2D98DE, 0xD95CB4E2, 0x3A4C164A
    .word 0xA4B44F38, 0xF38CA978, 0x8394D3F1, 0x4DFD8F35, 0x52C40B83, 0xF2F9CC6C, 0x39A0ADF9, 0x16311866
    .word 0x53EC98D0, 0x37411DD3, 0x927A4F3D, 0xFECE5604, 0xF05412DC, 0xB796FB09, 0xFC148786, 0x09D74255
    .word 0x4A4304A9, 0x108E302E, 0x6B0E3C14, 0x75985F97, 0xE8554586, 0xB902BA9E, 0x8090BFF5, 0xDD4CC697
    .word 0x455295D1, 0xABC641B5, 0xBABA8F7C, 0x79236B14, 0xFFE4EBA9, 0x8E5F5144, 0xA51EB2C9, 0xE34DF6B6
    .word 0x6EA67B44, 0xA932D405, 0x81E7937A, 0x80E63F7F, 0xC926583C, 0x207D0E03, 0xF412DE72, 0x5FE26B45
    .word 0x4EEE76A3, 0x1774FC0D, 0x5B89FF38, 0xB471C8A7, 0xB737E2F0, 0xD1B20CE7, 0x8C611C43, 0x8D194B29
    .word 0x2257A56B, 0x5F2F2D55, 0x4039E40A, 0xF3CFD52F, 0xA5AAC4DB, 0x7C29DF05, 0xF75456E6, 0x002E90A6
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
