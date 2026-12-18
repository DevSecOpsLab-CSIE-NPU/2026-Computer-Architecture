/* CP5 ROTL RV32I baseline for Ripes (identical body to WebRISC-V) */
.section .data
.align 2
.globl in_buf
in_buf:
    .word 0x3B82C576, 0x04A46D43, 0x910388AF, 0x9F2E8FA8
    .word 0xF2C90A31, 0x2EFEABB6, 0x9B76A2F6, 0x8E3E9AB7
    .word 0x5DC685BB, 0x66F0CD54, 0x32032F39, 0x962FCF01
    .word 0x6F77752E, 0xD6891F5E, 0xDE05F85E, 0x604A9CA5
    .word 0xB77D85A4, 0x2AA6DA0D, 0xD1DBCBBB, 0x9DFE2638
    .word 0x9386C351, 0xD394D518, 0xD35588DF, 0xA19E67B5
    .word 0xCD2ED2AB, 0xEC5CA47D, 0x433501D9, 0xDBA5D6A2
    .word 0x3284FE8E, 0xDE9E74C6, 0xCBC3AF8D, 0x3A689EC7
    .word 0xD8EE7947, 0x1EBBA037, 0x7A83259C, 0xAC93E69D
    .word 0xD88A4B3B, 0x330A9AD4, 0x8D032D6F, 0xDEF15737
    .word 0x94C99FB6, 0x747FD775, 0x4575CC38, 0x84CE7084
    .word 0x88B0B84C, 0x9C7141D6, 0xE136916F, 0x30685CA8
    .word 0xADFC2770, 0xAE9041A1, 0xFD68502F, 0x162FC351
    .word 0xA6F49043, 0xEC755434, 0xC060B215, 0xA765AB01
    .word 0xD8EC3E81, 0xB4673F7C, 0xB13066F5, 0x2DE43DFB
    .word 0xD492A55E, 0xD68AFEC1, 0xC5AC06B4, 0x74B76D39
.globl out_buf
out_buf:
    .space 256

.section .text
.globl _start
_start:
    addi s0, x0, 1024
    addi s1, x0, 1280
    addi s2, x0, 0
    addi s3, x0, 64
loop:
    lw   t0, 0(s0)
    andi t1, s2, 31
    beq  t1, x0, skip_rot
    addi t2, x0, 32
    sub  t2, t2, t1
    sll  t3, t0, t1
    srl  t4, t0, t2
    or   t0, t3, t4
skip_rot:
    sw   t0, 0(s1)
    addi s0, s0, 4
    addi s1, s1, 4
    addi s2, s2, 1
    bne  s2, s3, loop
    addi a7, x0, 93
    addi a0, x0, 0
    ecall
