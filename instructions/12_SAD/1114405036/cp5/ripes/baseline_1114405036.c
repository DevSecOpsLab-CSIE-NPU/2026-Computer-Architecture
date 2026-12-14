/* RV32IM baseline for Ripes: TOP2_4 over N packed words, no libc. */
#define N 64
unsigned int in_buf[N] = {
    0xE9E5BC43u,
    0x26314C69u,
    0x53E7D438u,
    0x86845352u,
    0xF29036B8u,
    0x26EA9C76u,
    0x53E68B62u,
    0x08F2D3EAu,
    0x2967D69Cu,
    0xC6D4D89Du,
    0x883C5F86u,
    0xAF01E1CBu,
    0x16115621u,
    0xAAE2578Cu,
    0x4C160E41u,
    0xF9125A7Du,
    0xFFC9C709u,
    0x53A40C2Fu,
    0x0EFA239Cu,
    0x9C852980u,
    0x10D66001u,
    0x20525E51u,
    0x7370E5C0u,
    0xB06C97D1u,
    0xA709556Fu,
    0x320AA501u,
    0x92C58AF2u,
    0xCCEB4325u,
    0x989140ACu,
    0xBF28CEF5u,
    0x0A22AD32u,
    0xCC3E348Bu,
    0xD1ABF575u,
    0x6B0A4F13u,
    0xA379AE06u,
    0xEAEBC58Du,
    0xEE0FEF2Fu,
    0x2594A1E9u,
    0xC7172FEEu,
    0x1BD1C780u,
    0x2CDCD30Bu,
    0xAF22E626u,
    0x5510C679u,
    0xE0E8FC36u,
    0x1FAF6B2Au,
    0x8B586A42u,
    0x5873E78Du,
    0x7995FAC5u,
    0xCB8CD0DEu,
    0xC249649Du,
    0xB9DB1624u,
    0x7E3FCD5Eu,
    0x57C7924Eu,
    0xF0FF45B1u,
    0x54BAD70Fu,
    0xD3422819u,
    0x43BA96AAu,
    0x68384912u,
    0x40300373u,
    0xA29E699Eu,
    0x4BA9DC84u,
    0xB7749441u,
    0xF242F48Fu,
    0x11B71C87u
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
