/* CP5 ROTL RV32I baseline for Ripes (identical body to WebRISC-V) */
.section .data
.align 2
.globl in_buf
in_buf:
    .word 0x5B4AA6D3, 0xD8FCCEEE, 0xDC6FFE35, 0x79FB7C24
    .word 0xB8E6DDEC, 0xA6B93E3E, 0x7E0B5456, 0x12AC08C3
    .word 0x621C422E, 0x1EEB3204, 0x27B64338, 0x7D930A94
    .word 0xA0E01ED1, 0x6E5BFC59, 0xCD4ABE2A, 0x4770EEAB
    .word 0xD56B148E, 0x4E487DC1, 0xDCEF8D8A, 0xAEB1C3FC
    .word 0x79586E5D, 0x5417AD3D, 0x960C0DDE, 0x6E260804
    .word 0xD884A91D, 0xC41201A7, 0x2DF8FA53, 0x807C9E13
    .word 0x3F0B667E, 0xAB2FD27D, 0x364C2DC2, 0x01531ADE
    .word 0xEB2283F1, 0x770E4BE3, 0x8571E6B5, 0x76DF0772
    .word 0x14B9EC75, 0x03C11D50, 0x486F59EE, 0x40BDA626
    .word 0x4FBB5DCD, 0x322B6AD8, 0xC8FE193D, 0xF0F23623
    .word 0xF85C4D82, 0x8DFAAD2E, 0x3738EB05, 0xC29049F4
    .word 0xA6ED12B1, 0x6BFCBA97, 0xEE0CD836, 0x82D551DE
    .word 0xF6FB1314, 0x52B2F596, 0x00904F1A, 0x2CAAA149
    .word 0x5DF09E5B, 0x32DB624E, 0xAD6BF935, 0xF506C525
    .word 0xB19B12EF, 0xD1606A6F, 0x257D1332, 0x45C619D7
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
