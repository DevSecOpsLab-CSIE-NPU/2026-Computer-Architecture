/* RV32IM baseline for Ripes: TOP2_4 over N packed words, no libc. */
#define N 64
unsigned int in_buf[N] = {
    0x3C02B59Fu,
    0x147C6BA1u,
    0x92EB9A90u,
    0xFF716E8Bu,
    0xC2397A96u,
    0x6C2D98DEu,
    0xD95CB4E2u,
    0x3A4C164Au,
    0xA4B44F38u,
    0xF38CA978u,
    0x8394D3F1u,
    0x4DFD8F35u,
    0x52C40B83u,
    0xF2F9CC6Cu,
    0x39A0ADF9u,
    0x16311866u,
    0x53EC98D0u,
    0x37411DD3u,
    0x927A4F3Du,
    0xFECE5604u,
    0xF05412DCu,
    0xB796FB09u,
    0xFC148786u,
    0x09D74255u,
    0x4A4304A9u,
    0x108E302Eu,
    0x6B0E3C14u,
    0x75985F97u,
    0xE8554586u,
    0xB902BA9Eu,
    0x8090BFF5u,
    0xDD4CC697u,
    0x455295D1u,
    0xABC641B5u,
    0xBABA8F7Cu,
    0x79236B14u,
    0xFFE4EBA9u,
    0x8E5F5144u,
    0xA51EB2C9u,
    0xE34DF6B6u,
    0x6EA67B44u,
    0xA932D405u,
    0x81E7937Au,
    0x80E63F7Fu,
    0xC926583Cu,
    0x207D0E03u,
    0xF412DE72u,
    0x5FE26B45u,
    0x4EEE76A3u,
    0x1774FC0Du,
    0x5B89FF38u,
    0xB471C8A7u,
    0xB737E2F0u,
    0xD1B20CE7u,
    0x8C611C43u,
    0x8D194B29u,
    0x2257A56Bu,
    0x5F2F2D55u,
    0x4039E40Au,
    0xF3CFD52Fu,
    0xA5AAC4DBu,
    0x7C29DF05u,
    0xF75456E6u,
    0x002E90A6u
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
