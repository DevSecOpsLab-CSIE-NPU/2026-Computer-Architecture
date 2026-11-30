/* RV32IM baseline for Ripes: TOP2_4 over N packed words, no libc. */
#define N 64
unsigned int in_buf[N] = {
    0x7F80FF01u,
    0x0380FFFBu,
    0x05050505u,
    0x80808080u,
    0x00010203u,
    0xFFFEFDFCu,
    0xFF00807Fu,
    0x2265B1F5u,
    0x91B7584Au,
    0xD8F16ADFu,
    0xCD613E30u,
    0xC386BBC4u,
    0x1027C4D1u,
    0x414C343Cu,
    0x1E2FEB89u,
    0x7ED4D57Bu,
    0xC2CE6F44u,
    0x7311D8A3u,
    0x78E51061u,
    0xA6CECC1Bu,
    0x612E7696u,
    0xC9E9C616u,
    0x35BF992Du,
    0x18072E8Cu,
    0x7CE42C82u,
    0x0741C7A8u,
    0xE4B06CE6u,
    0xD5F4B3B2u,
    0x63CA828Du,
    0x6EC9D286u,
    0x9B810E76u,
    0xC324C985u,
    0xC4647159u,
    0x008A05A6u,
    0xB2221A58u,
    0x7204E52Du,
    0x442E3D43u,
    0xB8B6D8FEu,
    0xCD447E35u,
    0x3A902931u,
    0x9755D4C1u,
    0xF1FD42A2u,
    0x1A2B8F1Fu,
    0xE6C3F339u,
    0x51431193u,
    0x07D4BEDCu,
    0x05B6E6E3u,
    0x06839EB9u,
    0xA648A7DDu,
    0x8A9A021Eu,
    0x025B413Fu,
    0xF06C144Au,
    0xE1988AD9u,
    0x619699CFu,
    0xAFBD67F9u,
    0x37730EDFu,
    0xF8130C42u,
    0x6C0FD4F5u,
    0xB9D179E0u,
    0x076F3787u,
    0x8712B8BCu,
    0x38C0C8FDu,
    0xC381E88Fu,
    0x701966A0u,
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
