.text
    addi a0, x0, 12
    addi a1, x0, -9
    min a0, a0, a1
    addi a2, x0, 7
    min a2, a0, a2
    min a3, x0, a2
    min a4, x0, x0
    min x0, a1, a2
    addi a5, x0, 3
    add a6, a5, a3
    sub a7, a5, a3
    slt t3, a3, a5
    andi t4, a3, 15
