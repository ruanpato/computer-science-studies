#include "stirling.h"

#include <string.h>

uint64_t triangle[MAX_ROWS + 1][32];
uint32_t stirling_calls = 0;

uint64_t stirling1(int32_t n, int32_t k) {
    stirling_calls++;
    if (n == k) {
        return 1;
    }
    if (k <= 0 || n < k) {
        return 0;
    }
    uint64_t same_column = stirling1(n - 1, k);
    return same_column * (uint32_t)(n - 1) + stirling1(n - 1, k - 1);
}

uint64_t stirling2(int32_t n, int32_t k) {
    stirling_calls++;
    if (n == k) {
        return 1;
    }
    if (k <= 0 || n < k) {
        return 0;
    }
    uint64_t same_column = stirling2(n - 1, k);
    return same_column * (uint32_t)k + stirling2(n - 1, k - 1);
}

uint64_t stirling_memo(int32_t n, int32_t k, int32_t kind) {
    stirling_calls++;
    if (n == k) {
        return 1;
    }
    if (k <= 0 || n < k) {
        return 0;
    }
    if (triangle[n][k] == 0) {
        uint64_t same_column = stirling_memo(n - 1, k, kind);
        uint32_t factor = (uint32_t)(kind == FIRST_KIND ? n - 1 : k);
        triangle[n][k] = same_column * factor + stirling_memo(n - 1, k - 1, kind);
    }
    return triangle[n][k];
}

void fill_iterative(int32_t kind, int32_t rows) {
    triangle[0][0] = 1;
    for (int32_t n = 1; n <= rows; n++) {
        for (int32_t k = 1; k <= n; k++) {
            uint32_t factor = (uint32_t)(kind == FIRST_KIND ? n - 1 : k);
            triangle[n][k] = triangle[n - 1][k] * factor + triangle[n - 1][k - 1];
        }
    }
}

void fill_triangle(int32_t kind, int32_t method, int32_t rows) {
    memset(triangle, 0, sizeof triangle);
    stirling_calls = 0;
    if (method == ITERATIVE) {
        fill_iterative(kind, rows);
        return;
    }
    /* From the last row up, so that the first call goes as deep as the triangle is tall. */
    for (int32_t n = rows; n >= 1; n--) {
        for (int32_t k = 1; k <= n; k++) {
            triangle[n][k] = method == MEMOISED   ? stirling_memo(n, k, kind)
                             : kind == FIRST_KIND ? stirling1(n, k)
                                                  : stirling2(n, k);
        }
    }
}

int32_t stirling1_word(int32_t n, int32_t k) {
    if (n == k) {
        return 1;
    }
    if (k <= 0 || n < k) {
        return 0;
    }
    return stirling1_word(n - 1, k) * (n - 1) + stirling1_word(n - 1, k - 1);
}

int32_t stirling2_word(int32_t n, int32_t k) {
    if (n == k) {
        return 1;
    }
    if (k <= 0 || n < k) {
        return 0;
    }
    return stirling2_word(n - 1, k) * k + stirling2_word(n - 1, k - 1);
}
