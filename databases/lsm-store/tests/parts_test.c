// The parts that work in memory: entries, the memtable and the Bloom filter.
#include "bloom.h"
#include "memtable.h"
#include "model.h"
#include <math.h>

static db_error_t error;

static void test_entries(void) {
    uint8_t bytes[300];
    entry_t entry = {slice_of("boto"), slice_of("pink"), false}, again;
    const uint8_t expected[] = {4, 0, 4, 0, 0, 0, 'b', 'o', 't', 'o', 'p', 'i', 'n', 'k'};
    const uint8_t tombstone[] = {4, 0, 255, 255, 255, 255, 'b', 'o', 't', 'o'};
    entry_put(bytes, &entry);
    CHECK(entry_size(&entry) == sizeof expected && memcmp(bytes, expected, sizeof expected) == 0);
    CHECK(entry_get(bytes, sizeof expected, &again) == sizeof expected);
    CHECK(compare_keys(again.key, entry.key) == 0 && compare_keys(again.value, entry.value) == 0);
    for (uint32_t length = 0; length < sizeof expected; length++)
        CHECK(entry_get(bytes, length, &again) == 0);
    entry.deleted = true;
    entry_put(bytes, &entry);
    CHECK(entry_size(&entry) == sizeof tombstone && memcmp(bytes, tombstone, sizeof tombstone) == 0);
    CHECK(entry_get(bytes, sizeof tombstone, &again) == sizeof tombstone && again.deleted);
    const uint8_t no_key[] = {0, 0, 1, 0, 0, 0, 'x'}, too_long[] = {1, 0, 1, 0, 0, 1, 'x'};
    CHECK(entry_get(no_key, sizeof no_key, &again) == 0 && entry_get(too_long, UINT32_MAX, &again) == 0);
    CHECK(compare_keys(slice_of("boto"), slice_of("botos")) < 0);
    CHECK(compare_keys(slice_of("\xc3\xa9"), slice_of("z")) > 0); // bytes, and not the letters of a language
    pass("an entry has the bytes of the README, and a cut one is refused");
}

static void test_memtable(void) {
    state_t state = {0};
    memtable_t *table = memtable_create();
    make_keys(6);
    bool seen[KEYS] = {false};
    for (int round = 0; round < 3000; round++) {
        entry_t change = random_change(&state, 50);
        CHECK_GOOD(memtable_put(table, &change, &error));
        for (int i = 0; i < KEYS; i++)
            seen[i] = seen[i] || change.key.bytes == keys[i].bytes;
        free((void *)change.value.bytes);
        if (round % 100 != 0)
            continue;
        uint64_t count = 0, bytes = 0;
        const memtable_node_t *node = memtable_seek(table, (slice_t){0});
        for (int i = 0; i < KEYS; i++) {
            const entry_t *entry = memtable_get(table, keys[i]);
            CHECK((entry != NULL) == seen[i]);
            if (entry == NULL)
                continue;
            CHECK(entry->deleted == (state.cells[i].value == 0) && same_value(entry->value, state.cells[i]));
            CHECK(node != NULL && memtable_entry(node) == entry && memtable_seek(table, keys[i]) == node);
            node = node == NULL ? NULL : memtable_next(node);
            count++;
            bytes += entry_size(entry);
        }
        CHECK(node == NULL && count == memtable_count(table) && bytes == memtable_bytes(table));
    }
    memtable_destroy(table);
    pass("the memtable keeps 3000 random changes in order, with the last one of each key, tombstones "
         "included");
}

static bool turned_on(const bloom_t *filter, uint64_t hash, const uint64_t *expected) {
    uint8_t array[4] = {0}, wanted[4] = {0};
    bloom_t alone = {filter->bits, filter->hashes, array};
    bloom_add(&alone, hash);
    for (int i = 0; i < filter->hashes; i++)
        wanted[expected[i] / 8] |= (uint8_t)(1 << expected[i] % 8);
    return memcmp(array, wanted, 4) == 0;
}

// The case that the README of probability-and-statistics/randomised-algorithms has for other programs.
static void test_small_filter(void) {
    static const struct {
        const char *key;
        uint64_t hash, positions[3];
    } cases[] = {{"pastel", 0x132d2c2fc4af358c, {12, 27, 10}},
                 {"coxinha", 0x582e3812be178d4c, {12, 31, 18}},
                 {"pamonha", 0xbd07c60df20574fc, {28, 9, 22}},
                 {"brigadeiro", 0x5eb4dcfbb4326143, {3, 30, 25}}};
    uint8_t array[4] = {0};
    const uint8_t expected[] = {0x08, 0x16, 0x44, 0xda};
    bloom_t filter = {32, 3, array};
    for (int i = 0; i < 4; i++) {
        uint64_t hash = bloom_hash(slice_of(cases[i].key));
        CHECK(hash == cases[i].hash && turned_on(&filter, hash, cases[i].positions));
        bloom_add(&filter, hash);
    }
    CHECK(memcmp(array, expected, 4) == 0);
    CHECK(!bloom_may_have(&filter, bloom_hash(slice_of("quibe"))));
    CHECK(!bloom_may_have(&filter, bloom_hash(slice_of("sushi"))));
    CHECK(bloom_may_have(&filter, bloom_hash(slice_of("pudim")))); // the false positive of that README
    pass("the Bloom filter has the hashes, the positions and the bytes of the one of the randomised "
         "algorithms");
}

// Adds count keys to a filter, asks for all of them and for others, and gives the share of the others that it
// takes for its own.
static double filter_mistakes(uint32_t count, uint32_t bits_per_key, int strangers, double *expected) {
    char key[32];
    int mistakes = 0;
    bloom_t filter = {(uint64_t)count * bits_per_key, bloom_best_hashes(bits_per_key), NULL};
    filter.array = calloc((size_t)(filter.bits + 7) / 8, 1);
    for (uint32_t i = 0; i < count; i++) {
        snprintf(key, sizeof key, "capybara %u", i);
        bloom_add(&filter, bloom_hash(slice_of(key)));
    }
    for (uint32_t i = 0; i < count; i++) {
        snprintf(key, sizeof key, "capybara %u", i);
        CHECK(bloom_may_have(&filter, bloom_hash(slice_of(key))));
    }
    for (int i = 0; i < strangers; i++) {
        snprintf(key, sizeof key, "tapir %d", i);
        mistakes += bloom_may_have(&filter, bloom_hash(slice_of(key)));
    }
    *expected = bloom_expected_mistakes(&filter, count);
    free(filter.array);
    return (double)mistakes / strangers;
}

static void test_filter_mistakes(void) {
    // The number of hash functions and the rates that the other work has in its tables.
    static const struct {
        uint32_t bits;
        int hashes;
        double rate;
    } cases[] = {{2, 1, 0.39355},   {4, 3, 0.14696},    {6, 4, 0.056087},    {8, 6, 0.021594},
                 {10, 7, 0.008201}, {12, 8, 0.0031454}, {16, 11, 0.00045931}};
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        double expected, measured = filter_mistakes(1000, cases[i].bits, 50000, &expected);
        CHECK(bloom_best_hashes(cases[i].bits) == cases[i].hashes);
        CHECK(fabs(expected - cases[i].rate) < 0.002 * cases[i].rate);
        // The bits that are on change from filter to filter, and the strangers are a sample: six deviations
        // of the sample, and 10% more for the filter.
        CHECK(fabs(measured - expected) < 6 * sqrt(expected / 50000) + 0.1 * expected);
    }
    bloom_t none = {0};
    CHECK(bloom_may_have(&none, 42) && bloom_expected_mistakes(&none, 10) == 1);
    CHECK(bloom_best_hashes(1) == 1 && bloom_best_hashes(64) <= MOST_HASHES);
    pass("no key that was added is refused, and the share of false positives is the one of the formula");
}

int main(void) {
    test_entries();
    test_memtable();
    test_small_filter();
    test_filter_mistakes();
    return failures == 0 ? 0 : 1;
}
