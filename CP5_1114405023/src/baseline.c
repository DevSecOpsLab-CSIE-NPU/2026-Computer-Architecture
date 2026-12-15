/* RV32IM baseline for Ripes: TOP2_4 over N packed words, no libc. */
#define N 64
#include "in_buf_1114405023.h"
unsigned int out_buf[N];

static inline int imax(int a, int b) { return a > b ? a : b; }
static inline int imin(int a, int b) { return a < b ? a : b; }

static unsigned int top2_4_ref(unsigned int packed)
{
    int a = (signed char)(packed);
    int b = (signed char)(packed >> 8);
    int c = (signed char)(packed >> 16);
    int d = (signed char)(packed >> 24);
    int a1 = imax(a, b), b1 = imin(a, b);
    int c1 = imax(c, d), d1 = imin(c, d);
    int mx = imax(a1, c1);
    int second = imax(imin(a1, c1), imax(b1, d1));
    return (((unsigned int)second & 0xFF) << 8) | ((unsigned int)mx & 0xFF);
}

void _start(void)
{
    for (int i = 0; i < N; i++)
        out_buf[i] = top2_4_ref(in_buf[i]);
    /* exit: a7=93, a0=0, ecall */
    __asm__ volatile("li a7, 93\n li a0, 0\n ecall" ::: "a7", "a0");
    for (;;) ;
}
