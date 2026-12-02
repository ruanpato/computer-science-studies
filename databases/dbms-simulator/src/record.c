#include "record.h"
#include "bytes.h"
#include "values.h"
#include <string.h>

enum { IN_THE_ROW = 0, OUT_OF_THE_ROW = 1, INTEGER_SIZE = 8, SHORT_TEXT_HEADER = 3, LONG_TEXT_SIZE = 9 };

static uint32_t short_text_size(const value_t *value) {
    return SHORT_TEXT_HEADER + value->length;
}

// Chooses which texts go out of the row and returns the size of the record.
static uint32_t plan_record(const table_t *table, const value_t *row, bool *out_of_the_row) {
    uint32_t size = 0;
    for (int i = 0; i < table->column_count; i++) {
        out_of_the_row[i] = false;
        size += row[i].type == TYPE_INTEGER ? INTEGER_SIZE : short_text_size(&row[i]);
    }
    while (size > table->rows.page_size / ROW_SHARE) {
        int longest = -1;
        for (int i = 0; i < table->column_count; i++)
            if (row[i].type == TYPE_TEXT && !out_of_the_row[i] && short_text_size(&row[i]) > LONG_TEXT_SIZE &&
                (longest < 0 || row[i].length > row[longest].length))
                longest = i;
        if (longest < 0)
            break;
        out_of_the_row[longest] = true;
        size -= short_text_size(&row[longest]) - LONG_TEXT_SIZE;
    }
    return size;
}

uint32_t record_size(const table_t *table, const value_t *row) {
    bool out_of_the_row[MOST_COLUMNS];
    return plan_record(table, row, out_of_the_row);
}

uint32_t record_widest_size(const column_t *columns, int column_count) {
    uint32_t size = 0;
    for (int i = 0; i < column_count; i++)
        size += columns[i].type == TYPE_INTEGER ? INTEGER_SIZE : LONG_TEXT_SIZE;
    return size;
}

bool record_encode(table_t *table, const value_t *row, uint8_t *record, db_error_t *error) {
    bool out_of_the_row[MOST_COLUMNS];
    plan_record(table, row, out_of_the_row);
    for (int i = 0; i < table->column_count; i++) {
        uint32_t first;
        if (row[i].type == TYPE_INTEGER) {
            put_u64(record, (uint64_t)row[i].integer);
            record += INTEGER_SIZE;
        } else if (out_of_the_row[i]) {
            if (!values_write(&table->values, row[i].text, row[i].length, &first, error))
                return false;
            record[0] = OUT_OF_THE_ROW;
            put_u32(record + 1, row[i].length);
            put_u32(record + 5, first);
            record += LONG_TEXT_SIZE;
        } else {
            record[0] = IN_THE_ROW;
            put_u16(record + 1, (uint16_t)row[i].length);
            if (row[i].length > 0)
                memcpy(record + SHORT_TEXT_HEADER, row[i].text, row[i].length);
            record += short_text_size(&row[i]);
        }
    }
    return true;
}

// Copies one value and returns how many bytes it took, or 0 when the bytes are not a value of that type.
static uint32_t decode_value(const uint8_t *bytes, uint32_t left, value_t *value, uint32_t *first_page) {
    *first_page = 0;
    if (value->type == TYPE_INTEGER) {
        if (left < INTEGER_SIZE)
            return 0;
        value->integer = get_i64(bytes);
        return INTEGER_SIZE;
    }
    if (left >= LONG_TEXT_SIZE && bytes[0] == OUT_OF_THE_ROW) {
        value->length = get_u32(bytes + 1);
        *first_page = get_u32(bytes + 5);
        return value->length == 0 || *first_page == 0 ? 0 : LONG_TEXT_SIZE;
    }
    if (left < SHORT_TEXT_HEADER || bytes[0] != IN_THE_ROW)
        return 0;
    value->length = get_u16(bytes + 1);
    value->text = (const char *)bytes + SHORT_TEXT_HEADER;
    return short_text_size(value) <= left ? short_text_size(value) : 0;
}

bool table_decode(const table_t *table, const uint8_t *page, int slot, value_t *row, uint32_t *first_pages) {
    uint32_t left;
    const uint8_t *record = rows_get(page, slot, &left);
    if (record == NULL)
        return false;
    for (int i = 0; i < table->column_count; i++) {
        row[i] = (value_t){.type = table->columns[i].type, .text = ""};
        uint32_t size = decode_value(record, left, &row[i], &first_pages[i]);
        if (size == 0)
            return false;
        record += size;
        left -= size;
    }
    return left == 0;
}
