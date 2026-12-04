/* RV32IM baseline for Ripes: TOP2_4 over N packed words, no libc. */
#define N 64
unsigned int in_buf[64] = {
    0xB9F2D80Cu,
    0x45C1C0A0u,
    0x1E203904u,
    0xF8244337u,
    0x5F9E9636u,
    0x0FB99E5Fu,
    0xB8435350u,
    0x346D5364u,
    0x886BCD30u,
    0xBBA12CBFu,
    0xE4CBFB47u,
    0x8E7872BDu,
    0x1EC19AC9u,
    0xE2EFE687u,
    0x0231496Au,
    0x9E64DF16u,
    0x8085F912u,
    0x175A8C33u,
    0x35CB1A00u,
    0xFF05D9DDu,
    0x49BD703Bu,
    0x53F45C10u,
    0x8093661Fu,
    0x5BDC6ACBu,
    0x3EF408ADu,
    0x8979F7FBu,
    0x41F56BE4u,
    0xF8D2681Eu,
    0xBA92AAF5u,
    0x2EBFD161u,
    0x259805D4u,
    0x20E21940u,
    0x025BF38Cu,
    0x1B8170BDu,
    0x94EF1AB3u,
    0xD18D0480u,
    0x96F5CA62u,
    0x591A017Cu,
    0xFD89E2FEu,
    0xE5D691BFu,
    0xF0BA504Cu,
    0x72B15CFCu,
    0x7D88B3EBu,
    0xD614DE93u,
    0x3FCD72D7u,
    0x6884F39Cu,
    0x459070B7u,
    0x6FBE91AEu,
    0xF0ED7C71u,
    0xC42E87FDu,
    0x23118491u,
    0xBE6E733Cu,
    0x967D58CAu,
    0x2853A6EDu,
    0x1BFD768Fu,
    0x28201F9Au,
    0x1A54DEF6u,
    0x8572E668u,
    0xD43FB5B5u,
    0xCE2E9E95u,
    0x1387FF87u,
    0x44E2C44Bu,
    0x60218B05u,
    0x0BA3F84Au
};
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
