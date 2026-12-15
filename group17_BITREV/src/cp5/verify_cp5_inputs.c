#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

#include "../c_baseline/bitrev.h"
#include "in_buf_1114405042.h"

static uint32_t reference_bitrev(uint32_t value)
{
    uint32_t result = 0;
    for (unsigned bit = 0; bit < 32; ++bit) {
        result |= ((value >> bit) & 1u) << (31u - bit);
    }
    return result;
}

int main(void)
{
    for (unsigned i = 0; i < BITREV_CP5_COUNT; ++i) {
        uint32_t actual = bitrev(in_buf[i]);
        uint32_t reference = reference_bitrev(in_buf[i]);
        if (actual != reference) {
            fprintf(stderr, "vector %u failed: input=0x%08" PRIX32
                    " actual=0x%08" PRIX32 " reference=0x%08" PRIX32 "\n",
                    i, in_buf[i], actual, reference);
            return 1;
        }
    }

    printf("BITREV CP5 personal vectors: %u/%u PASS (C baseline == bitwise reference)\n",
           (unsigned)BITREV_CP5_COUNT, (unsigned)BITREV_CP5_COUNT);
    return 0;
}
