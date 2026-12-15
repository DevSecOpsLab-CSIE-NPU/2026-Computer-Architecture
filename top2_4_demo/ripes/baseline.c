/* RV32IM baseline for Ripes: TOP2_4 over N packed words, no libc. */
#define N 64
unsigned int in_buf[N] = {
    0xFFA4F30Fu,
    0xC64C7DA5u,
    0x7C7C445Eu,
    0x25FE1248u,
    0x2D7F4739u,
    0x73B0AA01u,
    0xA00153CAu,
    0xC91DA873u,
    0xC9F595A0u,
    0x3FE32408u,
    0x2269F769u,
    0x81E47541u,
    0xF824ECC2u,
    0xBE163260u,
    0xE46A4061u,
    0xF5A8F88Cu,
    0x81787AC2u,
    0x87FEAB7Cu,
    0xEEA431E0u,
    0xB137A48Du,
    0x6EA0FBDAu,
    0xCEAC28D1u,
    0xAB320B82u,
    0x0D341785u,
    0x6D8BC7FCu,
    0xC9FF1FF9u,
    0x160BCC11u,
    0x35714ADEu,
    0x90A81DEAu,
    0x860301F8u,
    0x360A7CB5u,
    0xA4A2DF19u,
    0x1AAF6602u,
    0xD3C6EB21u,
    0xD3C6C64Bu,
    0xFC3F510Du,
    0x31395367u,
    0x94EA8DC2u,
    0x5279DE1Cu,
    0xEDD24004u,
    0xC42C10BBu,
    0xE96E7E8Du,
    0x44A5A704u,
    0x0845BD8Bu,
    0xE89CC314u,
    0xBE2701A6u,
    0x4AB8FA09u,
    0x7ACE45B2u,
    0xE3EE0944u,
    0xF96B67C9u,
    0x4408B9D8u,
    0x9A6B1889u,
    0x26FE9B7Bu,
    0x361CA094u,
    0xA7764550u,
    0xC77B234Fu,
    0x37B9133Du,
    0x587FA6FDu,
    0xCAB6160Du,
    0x75DFC3DBu,
    0x753B9848u,
    0xD7CDE382u,
    0x43388A13u,
    0x2B79C56Bu,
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
