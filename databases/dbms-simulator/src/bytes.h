// Whole numbers in a page are unsigned and little-endian: the byte with the lowest value comes first, on
// every machine. A signed number is stored in two's complement.
#ifndef BYTES_H
#define BYTES_H

#include <stdint.h>

static inline uint16_t get_u16(const uint8_t *bytes) {
    return (uint16_t)(bytes[0] | bytes[1] << 8);
}

static inline uint32_t get_u32(const uint8_t *bytes) {
    return get_u16(bytes) | (uint32_t)get_u16(bytes + 2) << 16;
}

static inline uint64_t get_u64(const uint8_t *bytes) {
    return get_u32(bytes) | (uint64_t)get_u32(bytes + 4) << 32;
}

static inline int64_t get_i64(const uint8_t *bytes) {
    uint64_t number = get_u64(bytes);
    return number <= INT64_MAX ? (int64_t)number : -(int64_t)(UINT64_MAX - number) - 1;
}

static inline void put_u16(uint8_t *bytes, uint16_t number) {
    bytes[0] = (uint8_t)number;
    bytes[1] = (uint8_t)(number >> 8);
}

static inline void put_u32(uint8_t *bytes, uint32_t number) {
    put_u16(bytes, (uint16_t)number);
    put_u16(bytes + 2, (uint16_t)(number >> 16));
}

static inline void put_u64(uint8_t *bytes, uint64_t number) {
    put_u32(bytes, (uint32_t)number);
    put_u32(bytes + 4, (uint32_t)(number >> 32));
}

#endif
