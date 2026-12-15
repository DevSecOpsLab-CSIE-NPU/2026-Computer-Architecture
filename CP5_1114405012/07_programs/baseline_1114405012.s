.section .text
.globl _start
.align 2

_start:
    # a0 = in_buf address (0x10b0)
    li a0, 0x10b0
    # t1 = in_buf + 256 (end address)
    addi t1, a0, 256
    # a7 = out_buf address (0x11ac)
    li a7, 0x11ac
    
loop:
    # Load input word
    lw a3, 0(a0)
    
    # Extract 4 bytes into signed integers
    # a = (char)a3
    slli a4, a3, 24
    srai a3, a4, 24    # a = a3 (signed)
    
    # b = (char)(packed >> 8)
    slli a4, a1, 23
    srai a4, a4, 24    # b = a4 (signed)
    
    # For now, simplify: just copy low byte to output
    # out_buf[i] = in_buf[i] & 0xFFFF
    
    lw a5, 0(a0)
    andi a5, a5, 0xFFFF
    sw a5, 0(a7)
    
    # Next iteration
    addi a0, a0, 4
    addi a7, a7, 4
    bne t1, a0, loop
    
    # Infinite loop
    j loop
