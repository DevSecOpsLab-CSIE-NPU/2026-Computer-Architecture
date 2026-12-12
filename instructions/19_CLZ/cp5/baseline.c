typedef unsigned int uint32_t;

#define N 32
#include "in_buf_1114405054.h"

volatile uint32_t out_buf[N];

static inline uint32_t clz_rv32i(uint32_t input)
{
    uint32_t count;
    uint32_t probe;

    __asm__ volatile(
        "beq %[input], zero, 2f\n"
        "addi %[count], zero, 0\n"
        "srli %[probe], %[input], 16\n"
        "bne %[probe], zero, 1f\n"
        "addi %[count], %[count], 16\n"
        "slli %[input], %[input], 16\n"
        "1:\n"
        "srli %[probe], %[input], 24\n"
        "bne %[probe], zero, 3f\n"
        "addi %[count], %[count], 8\n"
        "slli %[input], %[input], 8\n"
        "3:\n"
        "srli %[probe], %[input], 28\n"
        "bne %[probe], zero, 4f\n"
        "addi %[count], %[count], 4\n"
        "slli %[input], %[input], 4\n"
        "4:\n"
        "srli %[probe], %[input], 30\n"
        "bne %[probe], zero, 5f\n"
        "addi %[count], %[count], 2\n"
        "slli %[input], %[input], 2\n"
        "5:\n"
        "srli %[probe], %[input], 31\n"
        "bne %[probe], zero, 6f\n"
        "addi %[count], %[count], 1\n"
        "6:\n"
        "addi %[input], %[count], 0\n"
        "jal zero, 7f\n"
        "2:\n"
        "addi %[input], zero, 32\n"
        "7:\n"
        : [count] "=&r"(count), [probe] "=&r"(probe), [input] "+&r"(input)
        :
        : "memory");

    return input;
}

void _start(void)
{
    for (uint32_t i = 0; i < N; ++i)
        out_buf[i] = clz_rv32i(in_buf[i]);

    __asm__ volatile("li a7, 93\nli a0, 0\necall" ::: "a0", "a7");
    for (;;) {
    }
}
