/* RV32IM baseline for Ripes: TOP2_4 over N packed words, no libc. */
#define N 64
unsigned int in_buf[N] = {
    0x637CF1B4u,
    0x026B167Cu,
    0x4C706E3Au,
    0x183B4493u,
    0xF05E1767u,
    0x0718E10Bu,
    0xAE3E81ACu,
    0x656C9FE3u,
    0xA6B5F9C8u,
    0x0E17F664u,
    0x1F45E0C8u,
    0x83097D7Bu,
    0x4C34459Cu,
    0x4D75FD84u,
    0xA067117Au,
    0xCA1AC60Eu,
    0x77A33444u,
    0x4CD55A53u,
    0x27BD4EBAu,
    0x4A027517u,
    0xDAD575B4u,
    0xB332C5EFu,
    0x5856C9A7u,
    0x8672D552u,
    0x66225A1Fu,
    0x0D5B6F08u,
    0x0E2589C0u,
    0x3CFF0FECu,
    0x0A803898u,
    0x3DC77404u,
    0x8452B295u,
    0xCE59E474u,
    0xB5FC02ECu,
    0xF543CA77u,
    0x420BC19Fu,
    0xE0DC60BAu,
    0xB322AD4Cu,
    0xCF19FC14u,
    0x863DA507u,
    0x7C8E40FBu,
    0x6FE5F8E3u,
    0x78D8344Bu,
    0xE16D063Bu,
    0x9BF88CD6u,
    0x589B65C8u,
    0x727C868Fu,
    0xE7703CB5u,
    0xBB730290u,
    0x9A25E241u,
    0xF10456B0u,
    0xFAC00A35u,
    0xBFDD4802u,
    0x1223065Fu,
    0x384C1F4Fu,
    0x8A5659AFu,
    0xF7FAE57Au,
    0x362A207Fu,
    0x8B6CD8E0u,
    0xDF704665u,
    0x80227A5Du,
    0xA768D856u,
    0x9C44ECAFu,
    0xE8F66DE9u,
    0x78269534u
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
