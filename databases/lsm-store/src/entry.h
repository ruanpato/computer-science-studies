// Keys, values and entries, and the bytes that an entry takes in the log and in a sorted file.
//
// A key and a value are any bytes. Keys are compared byte by byte, and a key that is the beginning of another
// comes before it. An entry says what happened to a key: it has a value now, or it was deleted. The second
// one is called a tombstone, and it takes part in everything that an entry with a value does.
//
//   offset  size  field
//        0     2  length of the key
//        2     4  length of the value, or 0xFFFFFFFF for a tombstone
//        6        the key, and the value
#ifndef ENTRY_H
#define ENTRY_H

#include "error.h"
#include <stdint.h>

#define ENTRY_HEADER 6
#define LONGEST_VALUE (1u << 24)

typedef struct {
    const uint8_t *bytes;
    uint32_t length;
} slice_t;

typedef struct {
    slice_t key, value;
    bool deleted; // a tombstone, whose value is empty
} entry_t;

// Negative when a comes before b, zero when they are equal, positive when a comes after b.
int compare_keys(slice_t a, slice_t b);

slice_t slice_of(const char *text);

uint32_t entry_size(const entry_t *entry);
void entry_put(uint8_t *bytes, const entry_t *entry);

// Reads the entry at the beginning of the bytes. Returns its size, or 0 when it does not fit in them. The
// entry points to the bytes.
uint32_t entry_get(const uint8_t *bytes, uint32_t available, entry_t *entry);

// Bytes that grow. An empty one is all zeros, and buffer_free() makes it empty again.
typedef struct {
    uint8_t *bytes;
    uint32_t length, room;
} buffer_t;

// Makes the buffer longer, and returns where the new bytes start, or NULL, with an error, without memory.
uint8_t *buffer_extend(buffer_t *buffer, uint32_t length, db_error_t *error);
void buffer_free(buffer_t *buffer);

#endif
