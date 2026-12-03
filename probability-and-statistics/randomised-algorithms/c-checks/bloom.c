/* The format of the Bloom filter of randomised/bloom.py, in C.
 *
 *   bloom <bits> <hashes> <key>...
 *
 * adds the keys and prints one line for each, with its mixed hash and its positions, and then the bytes of
 * the filter. round_trip.py compares them with what Python computes. */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

/* The 64-bit FNV-1a hash (RFC 9923) and fmix64, the last step of MurmurHash3. */
static uint64_t hash64(const char *key) {
    uint64_t h = UINT64_C(0xcbf29ce484222325);
    for (const unsigned char *byte = (const unsigned char *)key; *byte; byte++)
        h = (h ^ *byte) * UINT64_C(0x100000001b3);
    h = (h ^ h >> 33) * UINT64_C(0xff51afd7ed558ccd);
    h = (h ^ h >> 33) * UINT64_C(0xc4ceb9fe1a85ec53);
    return h ^ h >> 33;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: bloom <bits> <hashes> <key>...\n");
        return 2;
    }
    uint64_t bits = strtoull(argv[1], NULL, 10), hashes = strtoull(argv[2], NULL, 10);
    if (bits < 1 || bits > UINT64_C(1) << 32 || hashes < 1) {
        fprintf(stderr, "error: a filter needs from 1 to 2^32 bits and at least one hash function\n");
        return 2;
    }
    size_t size = (size_t)((bits + 7) / 8);
    unsigned char *array = calloc(size, 1);
    if (!array) {
        fprintf(stderr, "error: not enough memory for %" PRIu64 " bits\n", bits);
        return 1;
    }
    for (int k = 3; k < argc; k++) {
        uint64_t h = hash64(argv[k]);
        uint64_t a = h & UINT64_C(0xffffffff), b = h >> 32 | 1;
        printf("%016" PRIx64, h);
        for (uint64_t i = 0; i < hashes; i++) {
            uint64_t j = (a + i * b) % bits;
            array[j >> 3] |= (unsigned char)(1 << (j & 7));
            printf(" %" PRIu64, j);
        }
        printf("\n");
    }
    for (size_t i = 0; i < size; i++)
        printf("%02x%c", array[i], i + 1 < size ? ' ' : '\n');
    free(array);
    return 0;
}
