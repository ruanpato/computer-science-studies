#include "array.h"

#include <stdio.h>

#include "io.h"

void read_values(int32_t *values, int n) {
    for (int i = 0; i < n; i++) {
        values[i] = read_int();
    }
}

void print_array(const int32_t *values, int n) {
    if (n == 0) {
        printf("(empty)");
    }
    for (int i = 0; i < n; i++) {
        printf(i == 0 ? "%d" : " %d", (int)values[i]);
    }
    putchar('\n');
}

int min_index(const int32_t *values, int n, int32_t *minimum) {
    int index = 0;
    for (int i = 1; i < n; i++) {
        if (values[i] < values[index]) {
            index = i;
        }
    }
    *minimum = values[index];
    return index;
}

void swap(int32_t *values, int i, int j) {
    int32_t kept = values[i];
    values[i] = values[j];
    values[j] = kept;
}

void selection_sort(int32_t *values, int n) {
    for (int i = 0; i < n - 1; i++) {
        int32_t minimum;
        int smallest = i + min_index(values + i, n - i, &minimum);
        if (smallest != i) {
            swap(values, i, smallest);
        }
    }
}
