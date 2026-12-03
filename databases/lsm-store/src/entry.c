#include "entry.h"
#include "bytes.h"
#include <stdlib.h>
#include <string.h>

#define TOMBSTONE 0xFFFFFFFFu

int compare_keys(slice_t a, slice_t b) {
    uint32_t shorter = a.length < b.length ? a.length : b.length;
    int order = shorter == 0 ? 0 : memcmp(a.bytes, b.bytes, shorter);
    return order != 0 ? order : (a.length > b.length) - (a.length < b.length);
}

slice_t slice_of(const char *text) {
    return (slice_t){(const uint8_t *)text, (uint32_t)strlen(text)};
}

uint32_t entry_size(const entry_t *entry) {
    return ENTRY_HEADER + entry->key.length + (entry->deleted ? 0 : entry->value.length);
}

void entry_put(uint8_t *bytes, const entry_t *entry) {
    put_u16(bytes, (uint16_t)entry->key.length);
    put_u32(bytes + 2, entry->deleted ? TOMBSTONE : entry->value.length);
    memcpy(bytes + ENTRY_HEADER, entry->key.bytes, entry->key.length);
    if (!entry->deleted && entry->value.length > 0)
        memcpy(bytes + ENTRY_HEADER + entry->key.length, entry->value.bytes, entry->value.length);
}

uint32_t entry_get(const uint8_t *bytes, uint32_t available, entry_t *entry) {
    if (available < ENTRY_HEADER)
        return 0;
    uint32_t key = get_u16(bytes), value = get_u32(bytes + 2);
    bool deleted = value == TOMBSTONE;
    if (deleted)
        value = 0;
    if (key == 0 || key > available - ENTRY_HEADER || value > LONGEST_VALUE ||
        value > available - ENTRY_HEADER - key)
        return 0;
    *entry = (entry_t){{bytes + ENTRY_HEADER, key}, {bytes + ENTRY_HEADER + key, value}, deleted};
    return ENTRY_HEADER + key + value;
}

uint8_t *buffer_extend(buffer_t *buffer, uint32_t length, db_error_t *error) {
    uint64_t needed = (uint64_t)buffer->length + length;
    if (needed > buffer->room) {
        uint64_t room = needed + needed / 2 + 64;
        uint8_t *bytes = room > UINT32_MAX ? NULL : realloc(buffer->bytes, room);
        if (bytes == NULL) {
            fail(error, "there is not enough memory for %llu bytes", (unsigned long long)needed);
            return NULL;
        }
        buffer->bytes = bytes;
        buffer->room = (uint32_t)room;
    }
    uint8_t *start = buffer->bytes + buffer->length;
    buffer->length = (uint32_t)needed;
    return start;
}

void buffer_free(buffer_t *buffer) {
    free(buffer->bytes);
    *buffer = (buffer_t){0};
}
