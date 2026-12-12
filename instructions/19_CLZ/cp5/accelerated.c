typedef unsigned int uint32_t;

#define N 32
#include "in_buf_1114405054.h"

volatile uint32_t out_buf[N];

static inline uint32_t clz_custom(uint32_t input)
{
    uint32_t result;
    __asm__ volatile(".insn r 0x0b, 5, 0, %0, %1, x0"
                     : "=r"(result)
                     : "r"(input));
    return result;
}

void _start(void)
{
    for (uint32_t i = 0; i < N; ++i)
        out_buf[i] = clz_custom(in_buf[i]);

    __asm__ volatile("li a7, 93\nli a0, 0\necall" ::: "a0", "a7");
    for (;;) {
    }
}
