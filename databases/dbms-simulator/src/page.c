#include "page.h"
#include "bytes.h"
#include <string.h>

enum { AT_CRC = 0, AT_NUMBER = 4, AT_TYPE = 8, AT_LEVEL = 9, AT_COUNT = 10, AT_LINK = 12, AT_RECORDS = 16 };

bool is_page_size(uint32_t size) {
    return size >= SMALLEST_PAGE && size <= LARGEST_PAGE && (size & (size - 1)) == 0;
}

void page_start(uint8_t *page, uint32_t page_size, page_type_t type, uint32_t number) {
    memset(page, 0, page_size);
    page[AT_TYPE] = (uint8_t)type;
    put_u32(page + AT_NUMBER, number);
}

page_type_t page_type(const uint8_t *page) {
    return (page_type_t)page[AT_TYPE];
}

uint8_t page_level(const uint8_t *page) {
    return page[AT_LEVEL];
}

void page_set_level(uint8_t *page, uint8_t level) {
    page[AT_LEVEL] = level;
}

uint16_t page_count(const uint8_t *page) {
    return get_u16(page + AT_COUNT);
}

void page_set_count(uint8_t *page, uint16_t count) {
    put_u16(page + AT_COUNT, count);
}

uint32_t page_link(const uint8_t *page) {
    return get_u32(page + AT_LINK);
}

void page_set_link(uint8_t *page, uint32_t link) {
    put_u32(page + AT_LINK, link);
}

// Bit by bit would be enough; a table with the result for each byte makes it some times faster.
uint32_t crc32_of(const uint8_t *bytes, uint32_t length) {
    static uint32_t table[256];
    if (table[1] == 0) {
        for (uint32_t byte = 0; byte < 256; byte++) {
            uint32_t remainder = byte;
            for (int bit = 0; bit < 8; bit++)
                remainder = remainder >> 1 ^ (remainder & 1 ? 0xEDB88320u : 0);
            table[byte] = remainder;
        }
    }
    uint32_t crc = 0xFFFFFFFFu;
    for (uint32_t i = 0; i < length; i++)
        crc = crc >> 8 ^ table[(crc ^ bytes[i]) & 0xFF];
    return ~crc;
}

void page_seal(uint8_t *page, uint32_t page_size, uint32_t number) {
    put_u32(page + AT_NUMBER, number);
    put_u32(page + AT_CRC, crc32_of(page + AT_NUMBER, page_size - AT_NUMBER));
}

uint32_t value_bytes_per_page(uint32_t page_size) {
    return page_size - PAGE_HEADER;
}

uint32_t leaf_most_keys(uint32_t page_size) {
    return (page_size - PAGE_HEADER) / TREE_KEY_SIZE;
}

uint32_t inner_most_keys(uint32_t page_size) {
    return (page_size - PAGE_HEADER - TREE_CHILD_SIZE) / TREE_PAIR_SIZE;
}

static const uint8_t *slot_at(const uint8_t *page, int slot) {
    return page + ROWS_SLOTS + slot * ROWS_SLOT_SIZE;
}

static uint32_t slots_end(const uint8_t *page) {
    return ROWS_SLOTS + (uint32_t)page_count(page) * ROWS_SLOT_SIZE;
}

static uint32_t record_bytes(const uint8_t *page) {
    uint32_t bytes = 0;
    for (int slot = 0; slot < page_count(page); slot++)
        bytes += get_u16(slot_at(page, slot) + 2);
    return bytes;
}

static const char *rows_problem(const uint8_t *page, uint32_t page_size) {
    uint32_t records = get_u16(page + AT_RECORDS);
    if (records > page_size || slots_end(page) > records)
        return "its slots and its records do not fit in it";
    for (int slot = 0; slot < page_count(page); slot++) {
        uint32_t offset = get_u16(slot_at(page, slot)), length = get_u16(slot_at(page, slot) + 2);
        if (offset == 0 && length == 0)
            continue;
        if (length == 0 || offset < records || offset + length > page_size)
            return "a slot points outside its records";
    }
    if (record_bytes(page) > page_size - records)
        return "its records overlap";
    return NULL;
}

const char *page_problem(const uint8_t *page, uint32_t page_size, uint32_t number) {
    if (get_u32(page + AT_CRC) != crc32_of(page + AT_NUMBER, page_size - AT_NUMBER))
        return "its checksum is wrong";
    if (get_u32(page + AT_NUMBER) != number)
        return "it has the number of another page";
    switch (page_type(page)) {
    case PAGE_ROWS:
        return rows_problem(page, page_size);
    case PAGE_VALUE:
        return page_count(page) == 0 || page_count(page) > value_bytes_per_page(page_size)
                   ? "it has an impossible number of bytes"
                   : NULL;
    case PAGE_LEAF:
        return page_level(page) != 0 || page_count(page) > leaf_most_keys(page_size)
                   ? "it has an impossible number of keys"
                   : NULL;
    case PAGE_INNER:
        return page_level(page) == 0 || page_count(page) == 0 || page_count(page) > inner_most_keys(page_size)
                   ? "it has an impossible number of keys"
                   : NULL;
    case PAGE_FILE_HEADER:
    case PAGE_FREE:
        return NULL;
    }
    return "it has an unknown type";
}

void rows_start(uint8_t *page, uint32_t page_size, uint32_t number) {
    page_start(page, page_size, PAGE_ROWS, number);
    put_u16(page + AT_RECORDS, (uint16_t)page_size);
}

uint32_t rows_longest_record(uint32_t page_size) {
    return page_size - ROWS_SLOTS - ROWS_SLOT_SIZE;
}

uint32_t rows_free_bytes(const uint8_t *page, uint32_t page_size) {
    return page_size - slots_end(page) - record_bytes(page);
}

// Moves every record to the end of the page, so that the free bytes are together.
static void join_free_bytes(uint8_t *page, uint32_t page_size) {
    uint8_t before[LARGEST_PAGE];
    memcpy(before, page, page_size);
    uint32_t start = page_size;
    for (int slot = 0; slot < page_count(page); slot++) {
        uint32_t offset = get_u16(slot_at(page, slot)), length = get_u16(slot_at(page, slot) + 2);
        if (length == 0)
            continue;
        start -= length;
        memcpy(page + start, before + offset, length);
        put_u16(page + ROWS_SLOTS + slot * ROWS_SLOT_SIZE, (uint16_t)start);
    }
    memset(page + slots_end(page), 0, start - slots_end(page));
    put_u16(page + AT_RECORDS, (uint16_t)start);
}

int rows_insert(uint8_t *page, uint32_t page_size, const uint8_t *record, uint32_t length) {
    int slot = 0;
    while (slot < page_count(page) && get_u16(slot_at(page, slot) + 2) != 0)
        slot++;
    uint32_t new_slot = slot == page_count(page) ? ROWS_SLOT_SIZE : 0;
    if (length == 0 || length + new_slot > rows_free_bytes(page, page_size))
        return -1;
    if (slots_end(page) + new_slot + length > get_u16(page + AT_RECORDS))
        join_free_bytes(page, page_size);
    if (new_slot != 0)
        page_set_count(page, (uint16_t)(page_count(page) + 1));
    uint16_t offset = (uint16_t)(get_u16(page + AT_RECORDS) - length);
    memcpy(page + offset, record, length);
    put_u16(page + AT_RECORDS, offset);
    put_u16(page + ROWS_SLOTS + slot * ROWS_SLOT_SIZE, offset);
    put_u16(page + ROWS_SLOTS + slot * ROWS_SLOT_SIZE + 2, (uint16_t)length);
    return slot;
}

const uint8_t *rows_get(const uint8_t *page, int slot, uint32_t *length) {
    if (slot < 0 || slot >= page_count(page) || get_u16(slot_at(page, slot) + 2) == 0)
        return NULL;
    *length = get_u16(slot_at(page, slot) + 2);
    return page + get_u16(slot_at(page, slot));
}

bool rows_delete(uint8_t *page, uint32_t page_size, int slot) {
    uint32_t length;
    if (rows_get(page, slot, &length) == NULL)
        return false;
    memset(page + get_u16(slot_at(page, slot)), 0, length);
    memset(page + ROWS_SLOTS + slot * ROWS_SLOT_SIZE, 0, ROWS_SLOT_SIZE);
    int count = page_count(page);
    while (count > 0 && get_u16(slot_at(page, count - 1) + 2) == 0)
        count--;
    page_set_count(page, (uint16_t)count);
    if (count == 0)
        put_u16(page + AT_RECORDS, (uint16_t)page_size);
    return true;
}
