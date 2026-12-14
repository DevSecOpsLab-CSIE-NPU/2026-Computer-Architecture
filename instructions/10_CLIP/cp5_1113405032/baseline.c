/* RV32IM baseline for Ripes: TOP2_4 over N packed words, no libc. */
#define N 64
unsigned int in_buf[N] = {
    0x756A7E41u,
    0x3C91E2F9u,
    0xD7BC45BEu,
    0x544FE530u,
    0xA172A6A7u,
    0x36077506u,
    0x3CF5277Au,
    0xACBC4438u,
    0x21DCEB90u,
    0x081A06BAu,
    0xFC4CCF92u,
    0x44183117u,
    0xCF027BF1u,
    0x6FFD0189u,
    0x577468F1u,
    0x8C73A566u,
    0x59CB3CAFu,
    0x81FE9ECFu,
    0x8A7E195Cu,
    0xB916D266u,
    0xFA51FCE3u,
    0x90097B22u,
    0x9057D0ABu,
    0x870F1B1Du,
    0xBC696035u,
    0x9E28E784u,
    0xBBD12D90u,
    0x2F6430FEu,
    0xCF4FC2FBu,
    0xC62F1D75u,
    0x1FDC2AEDu,
    0x6B9C434Eu,
    0x05351AD2u,
    0x3141F3D8u,
    0x0E9B6151u,
    0xDC363C59u,
    0x9BE2712Fu,
    0x32C35853u,
    0x500467ECu,
    0x5A1BE23Cu,
    0xA215D2EEu,
    0x340C9FBDu,
    0x736FF078u,
    0xB6E95E67u,
    0xFAE7878Cu,
    0x7C8027EBu,
    0x6E2C2ADFu,
    0xA8BA18E9u,
    0x75D318BDu,
    0x1DAF182Fu,
    0xC7CFE500u,
    0x52C6D5F1u,
    0xEDDC1AB3u,
    0x29CF6222u,
    0x0FDE0CBBu,
    0x63FE5563u,
    0x7E0833BCu,
    0x90061E2Du,
    0x1568F9A4u,
    0x336767C9u,
    0xFAACA889u,
    0x3B0AE71Eu,
    0x6CF147CCu,
    0x4B83EFC7u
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
