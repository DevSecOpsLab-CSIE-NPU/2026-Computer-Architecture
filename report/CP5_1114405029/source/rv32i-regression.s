.text
    addi a0, x0, -4
    addi a1, x0, 7
    add a2, a0, a1
    sub a3, a0, a1
    slt a4, a0, a1
    andi a5, a3, 15
    sw a3, 0(gp)
    lw a6, 0(gp)
    bne a6, a3, failed
    addi a7, x0, 19
    beq x0, x0, done
failed:
    addi a7, x0, -1
done:
    addi t0, x0, 5
