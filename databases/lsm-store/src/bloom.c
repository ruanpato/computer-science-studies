#include "bloom.h"
#include <math.h>

// The 64-bit FNV-1a hash, and fmix64, the last step of MurmurHash3.
uint64_t bloom_hash(slice_t key) {
    uint64_t h = UINT64_C(0xcbf29ce484222325);
    for (uint32_t i = 0; i < key.length; i++)
        h = (h ^ key.bytes[i]) * UINT64_C(0x100000001b3);
    h = (h ^ h >> 33) * UINT64_C(0xff51afd7ed558ccd);
    h = (h ^ h >> 33) * UINT64_C(0xc4ceb9fe1a85ec53);
    return h ^ h >> 33;
}

// Position number i of a key: the two halves of its hash are the start and the stride.
static uint64_t position(const bloom_t *filter, uint64_t hash, int i) {
    uint64_t start = hash & UINT64_C(0xffffffff), stride = hash >> 32 | 1;
    return (start + (uint64_t)i * stride) % filter->bits;
}

void bloom_add(bloom_t *filter, uint64_t hash) {
    for (int i = 0; i < filter->hashes; i++) {
        uint64_t bit = position(filter, hash, i);
        filter->array[bit >> 3] |= (uint8_t)(1 << (bit & 7));
    }
}

bool bloom_may_have(const bloom_t *filter, uint64_t hash) {
    for (int i = 0; filter->bits > 0 && i < filter->hashes; i++) {
        uint64_t bit = position(filter, hash, i);
        if ((filter->array[bit >> 3] >> (bit & 7) & 1) == 0)
            return false;
    }
    return true;
}

static double mistakes(double bits_per_key, int hashes) {
    return pow(1 - exp(-hashes / bits_per_key), hashes);
}

int bloom_best_hashes(double bits_per_key) {
    int below = (int)(bits_per_key * log(2));
    if (below < 1)
        return 1;
    if (below >= MOST_HASHES)
        return MOST_HASHES;
    return mistakes(bits_per_key, below) <= mistakes(bits_per_key, below + 1) ? below : below + 1;
}

double bloom_expected_mistakes(const bloom_t *filter, uint64_t keys) {
    if (filter->bits == 0)
        return 1;
    return keys == 0 ? 0 : mistakes((double)filter->bits / (double)keys, filter->hashes);
}
