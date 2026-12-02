// Tests of one page in memory: the bytes of the format, and the slotted page against a model.
#include "../src/bytes.h"
#include "../src/page.h"
#include "check.h"

static void test_numbers(void) {
    uint8_t bytes[8];
    put_u16(bytes, 0x1234);
    CHECK(bytes[0] == 0x34 && bytes[1] == 0x12 && get_u16(bytes) == 0x1234);
    put_u32(bytes, 0x89ABCDEFu);
    CHECK(bytes[0] == 0xEF && bytes[3] == 0x89 && get_u32(bytes) == 0x89ABCDEFu);
    const int64_t numbers[] = {0, 1, -1, 258, INT64_MAX, INT64_MIN, INT64_MIN + 1};
    for (size_t i = 0; i < sizeof numbers / sizeof numbers[0]; i++) {
        put_u64(bytes, (uint64_t)numbers[i]);
        CHECK(get_i64(bytes) == numbers[i]);
    }
    put_u64(bytes, (uint64_t)INT64_C(-2));
    CHECK(bytes[0] == 0xFE && bytes[7] == 0xFF);
    CHECK(crc32_of((const uint8_t *)"123456789", 9) == 0xCBF43926u);
    pass("numbers are little-endian, negative ones in two's complement, and the CRC-32 is the one of zlib");
}

// Two records in a page of 128 bytes: every byte is where the format says.
static void test_layout(void) {
    uint8_t page[SMALLEST_PAGE], expected[SMALLEST_PAGE] = {0};
    rows_start(page, SMALLEST_PAGE, 7);
    CHECK(rows_insert(page, SMALLEST_PAGE, (const uint8_t *)"Duck", 4) == 0);
    CHECK(rows_insert(page, SMALLEST_PAGE, (const uint8_t *)"Moose", 5) == 1);
    page_seal(page, SMALLEST_PAGE, 7);
    expected[4] = 7;                        // number of the page
    expected[8] = PAGE_ROWS;                // type
    expected[10] = 2;                       // slots
    expected[16] = 119;                     // where the records start
    expected[18] = 124, expected[20] = 4;   // slot 0: offset and length
    expected[22] = 119, expected[24] = 5;   // slot 1
    memcpy(expected + 119, "MooseDuck", 9); // the records, from the end of the page
    put_u32(expected, crc32_of(expected + 4, SMALLEST_PAGE - 4));
    CHECK(memcmp(page, expected, SMALLEST_PAGE) == 0);
    CHECK(page_problem(page, SMALLEST_PAGE, 7) == NULL);
    CHECK(page_problem(page, SMALLEST_PAGE, 8) != NULL);
    pass("a page with two records has every byte where the format says");
}

typedef struct {
    bool used;
    uint32_t length;
    uint8_t first; // the record has this byte, the next one, and so on
} model_slot_t;

static model_slot_t model[LARGEST_PAGE / ROWS_SLOT_SIZE];

static void make_record(uint8_t *record, uint32_t length, uint8_t first) {
    for (uint32_t i = 0; i < length; i++)
        record[i] = (uint8_t)(first + i);
}

static void compare_with_model(const uint8_t *page, uint32_t page_size, int slots) {
    uint32_t used = 0, length;
    uint8_t record[LARGEST_PAGE];
    CHECK(page_count(page) == slots);
    for (int slot = 0; slot < slots; slot++) {
        const uint8_t *found = rows_get(page, slot, &length);
        CHECK((found != NULL) == model[slot].used);
        if (found == NULL || !model[slot].used)
            continue;
        make_record(record, model[slot].length, model[slot].first);
        CHECK(length == model[slot].length && memcmp(found, record, length) == 0);
        used += length;
    }
    CHECK(rows_get(page, slots, &length) == NULL && rows_get(page, -1, &length) == NULL);
    CHECK(rows_free_bytes(page, page_size) ==
          page_size - ROWS_SLOTS - (uint32_t)slots * ROWS_SLOT_SIZE - used);
}

static void test_random_records(uint32_t page_size, int steps) {
    uint8_t page[LARGEST_PAGE], record[LARGEST_PAGE];
    int slots = 0, longest = page_size < 1024 ? (int)page_size : (int)page_size / 8;
    rows_start(page, page_size, 1);
    for (int step = 0; step < steps; step++) {
        bool growing = step / 100 % 2 == 0;
        if (random_below(10) < (growing ? 8 : 3)) {
            uint32_t length = 1 + (uint32_t)random_below(longest);
            uint8_t first = (uint8_t)random_below(256);
            int expected = 0;
            while (expected < slots && model[expected].used)
                expected++;
            bool fits = length + (expected == slots ? ROWS_SLOT_SIZE : 0) <= rows_free_bytes(page, page_size);
            make_record(record, length, first);
            CHECK(rows_insert(page, page_size, record, length) == (fits ? expected : -1));
            if (fits)
                model[expected] = (model_slot_t){true, length, first};
            slots += fits && expected == slots;
        } else {
            int slot = random_below(slots + 1);
            bool there = slot < slots && model[slot].used;
            CHECK(rows_delete(page, page_size, slot) == there);
            if (there)
                model[slot].used = false;
            while (slots > 0 && !model[slots - 1].used)
                slots--;
        }
        page_seal(page, page_size, 1);
        CHECK(page_problem(page, page_size, 1) == NULL);
        compare_with_model(page, page_size, slots);
    }
}

// Each line writes a wrong number in a right page, which has two records and the right CRC.
static void test_problems(void) {
    static const struct {
        int offset;
        uint16_t number;
    } wrong[] = {{16, 200}, {16, 20}, {16, 126}, {10, 60}, {18, 10},
                 {18, 126}, {20, 0},  {20, 60},  {24, 10}, {8, 99}};
    uint8_t page[SMALLEST_PAGE], right[SMALLEST_PAGE];
    rows_start(right, SMALLEST_PAGE, 1);
    rows_insert(right, SMALLEST_PAGE, (const uint8_t *)"Duck", 4);
    rows_insert(right, SMALLEST_PAGE, (const uint8_t *)"Moose", 5);
    for (size_t i = 0; i < sizeof wrong / sizeof wrong[0]; i++) {
        memcpy(page, right, sizeof page);
        put_u16(page + wrong[i].offset, wrong[i].number);
        page_seal(page, SMALLEST_PAGE, 1);
        CHECK(page_problem(page, SMALLEST_PAGE, 1) != NULL);
    }
    memcpy(page, right, sizeof page);
    put_u16(page + 18, 119); // the first slot takes the bytes of both records
    put_u16(page + 20, 9);
    page_seal(page, SMALLEST_PAGE, 1);
    CHECK(page_problem(page, SMALLEST_PAGE, 1) != NULL);
    page_seal(right, SMALLEST_PAGE, 1);
    for (int i = 0; i < SMALLEST_PAGE; i++) {
        right[i] ^= 0x10;
        CHECK(page_problem(right, SMALLEST_PAGE, 1) != NULL);
        right[i] ^= 0x10;
    }
    pass("a slot outside the records, records that overlap and one changed bit are noticed");
}

int main(void) {
    test_numbers();
    test_layout();
    for (uint32_t size = SMALLEST_PAGE; size <= LARGEST_PAGE; size *= 2)
        test_random_records(size, 2000);
    pass("2000 random insertions and deletions in a page of each size leave the records of a model");
    test_problems();
    return failures == 0 ? 0 : 1;
}
