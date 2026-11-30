#include "io.h"

#include <stdio.h>
#include <stdlib.h>

int32_t read_int(void) {
    int value;
    if (scanf("%d", &value) != 1) {
        printf("Expected an integer.\n");
        exit(1);
    }
    return (int32_t)value;
}

int32_t read_int_between(int32_t low, int32_t high) {
    int32_t value = read_int();
    if (value < low || value > high) {
        printf("Expected a number from %d to %d, got %d.\n", (int)low, (int)high, (int)value);
        exit(1);
    }
    return value;
}

int digit_count(int32_t value) {
    /* The magnitude as an unsigned number, so that -2^31 becomes 2^31. */
    uint32_t magnitude = value < 0 ? 0u - (uint32_t)value : (uint32_t)value;
    int count = value < 0 ? 2 : 1;
    for (uint32_t power = 10; magnitude >= power; power *= 10) {
        count++;
        if (power > UINT32_MAX / 10) {
            break; /* 10^9 is the last power of ten below 2^32 */
        }
    }
    return count;
}

void print_padded(int32_t value, int width) {
    for (int spaces = width - digit_count(value); spaces > 0; spaces--) {
        putchar(' ');
    }
    printf("%d", (int)value);
}
