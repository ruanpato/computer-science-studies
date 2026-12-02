#include "values.h"
#include <stdlib.h>
#include <string.h>

bool values_write(paged_file_t *file, const char *bytes, uint32_t length, uint32_t *first,
                  db_error_t *error) {
    uint8_t page[LARGEST_PAGE];
    uint32_t room = value_bytes_per_page(file->page_size), number;
    if (!file_allocate(file, &number, error))
        return false;
    *first = number;
    while (length > 0) {
        uint32_t count = length < room ? length : room, next = 0;
        if (length > count && !file_allocate(file, &next, error))
            return false;
        page_start(page, file->page_size, PAGE_VALUE, number);
        page_set_count(page, (uint16_t)count);
        page_set_link(page, next);
        memcpy(page + PAGE_HEADER, bytes, count);
        if (!file_write(file, number, page, error))
            return false;
        bytes += count;
        length -= count;
        number = next;
    }
    file->items++;
    file->header_changed = true;
    return true;
}

bool values_walk(paged_file_t *file, uint32_t first, uint32_t length, value_page_visitor_t visit,
                 void *context, db_error_t *error) {
    uint8_t page[LARGEST_PAGE];
    uint32_t room = value_bytes_per_page(file->page_size), number = first;
    while (length > 0) {
        uint32_t count = length < room ? length : room;
        if (!file_read(file, number, ALLOW(PAGE_VALUE), page, error))
            return false;
        if (page_count(page) != count || (page_link(page) == 0) != (length == count))
            return damaged(file, number, "the value that it is part of has another length", error);
        uint32_t next = page_link(page);
        if (!visit(number, page + PAGE_HEADER, count, context, error))
            return false;
        length -= count;
        number = next;
    }
    return true;
}

static bool copy_page(uint32_t number, const uint8_t *bytes, uint32_t count, void *context,
                      db_error_t *error) {
    (void)number;
    (void)error;
    char **end = context;
    memcpy(*end, bytes, count);
    *end += count;
    return true;
}

bool values_read(paged_file_t *file, uint32_t first, uint32_t length, char **bytes, db_error_t *error) {
    if (length == 0 || (length - 1) / value_bytes_per_page(file->page_size) + 1 >= file->page_count)
        return damaged(file, first, "a row says that this value is longer than the file", error);
    *bytes = malloc(length);
    if (*bytes == NULL)
        return fail(error, "there is not enough memory for a value of %u bytes", length);
    char *end = *bytes;
    if (values_walk(file, first, length, copy_page, &end, error))
        return true;
    free(*bytes);
    *bytes = NULL;
    return false;
}

static bool free_page(uint32_t number, const uint8_t *bytes, uint32_t count, void *context,
                      db_error_t *error) {
    (void)bytes;
    (void)count;
    return file_release(context, number, error);
}

bool values_free(paged_file_t *file, uint32_t first, uint32_t length, db_error_t *error) {
    if (!values_walk(file, first, length, free_page, file, error))
        return false;
    file->items--;
    file->header_changed = true;
    return true;
}
