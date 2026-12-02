/* Unit tests of the C routines against references written another way: the first rows as published, the
 * objects that the numbers count, enumerated one by one, and identities that tie each triangle to the
 * factorials, to the Bell numbers and to the other triangle. */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "../output.h"
#include "../stirling.h"

static int group_failures, groups_passed, groups_failed;

static void expect(uint64_t got, uint64_t expected, const char *what, int n, int k) {
    if (got != expected) {
        if (group_failures < 5) {
            printf("        | %s(%d, %d): got %" PRIu64 ", expected %" PRIu64 "\n", what, n, k, got,
                   expected);
        }
        group_failures++;
    }
}

static void end_group(const char *name) {
    printf("%s%s\n", group_failures == 0 ? "ok      " : "FAILED  ", name);
    if (group_failures == 0) {
        groups_passed++;
    } else {
        groups_failed++;
    }
    group_failures = 0;
}

static uint64_t compute(int kind, int n, int k) {
    return kind == FIRST_KIND ? stirling1(n, k) : stirling2(n, k);
}

static const char *const names[] = {"", "stirling1", "stirling2"};

/* Rows 0 to 6 with column 0, from A132393 and A008277 of the OEIS. */
static const uint64_t known[3][7][8] = {
    {{0}},
    {{1},
     {0, 1},
     {0, 1, 1},
     {0, 2, 3, 1},
     {0, 6, 11, 6, 1},
     {0, 24, 50, 35, 10, 1},
     {0, 120, 274, 225, 85, 15, 1}},
    {{1}, {0, 1}, {0, 1, 1}, {0, 1, 3, 1}, {0, 1, 7, 6, 1}, {0, 1, 15, 25, 10, 1}, {0, 1, 31, 90, 65, 15, 1}},
};

static void test_known_rows(void) {
    for (int kind = FIRST_KIND; kind <= SECOND_KIND; kind++) {
        for (int n = 0; n <= 6; n++) {
            for (int k = 0; k <= 7; k++) {
                expect(compute(kind, n, k), known[kind][n][k], names[kind], n, k);
            }
        }
    }
    end_group("rows 0 to 6 of both kinds are the published ones, with 0 for k = 0 and k > n");
}

/* Counts the permutations of n places by their number of cycles: position `at` takes each free value, and a
 * complete permutation is walked cycle by cycle. */
static void count_permutations(int n, int at, int *permutation, unsigned used, uint64_t *by_cycles) {
    if (at == n) {
        unsigned seen = 0;
        int cycles = 0;
        for (int start = 0; start < n; start++) {
            if (!(seen & (1u << start))) {
                cycles++;
                for (int i = start; !(seen & (1u << i)); i = permutation[i]) {
                    seen |= 1u << i;
                }
            }
        }
        by_cycles[cycles]++;
        return;
    }
    for (int value = 0; value < n; value++) {
        if (!(used & (1u << value))) {
            permutation[at] = value;
            count_permutations(n, at + 1, permutation, used | (1u << value), by_cycles);
        }
    }
}

/* Counts the partitions of n things by their number of blocks: each thing joins one of the blocks opened so
 * far or opens the next one, so no partition is counted twice. */
static void count_partitions(int things, int blocks, uint64_t *by_blocks) {
    if (things == 0) {
        by_blocks[blocks]++;
        return;
    }
    for (int block = 0; block <= blocks; block++) {
        count_partitions(things - 1, block == blocks ? blocks + 1 : blocks, by_blocks);
    }
}

static void test_enumeration(void) {
    for (int n = 1; n <= 8; n++) {
        uint64_t by_cycles[9] = {0};
        int permutation[8];
        count_permutations(n, 0, permutation, 0, by_cycles);
        for (int k = 1; k <= n; k++) {
            expect(stirling1(n, k), by_cycles[k], "permutations by cycles", n, k);
        }
    }
    end_group("c(n, k) counts the permutations of n with k cycles, all of them listed, up to n = 8");
    for (int n = 1; n <= 10; n++) {
        uint64_t by_blocks[11] = {0};
        count_partitions(n, 0, by_blocks);
        for (int k = 1; k <= n; k++) {
            expect(stirling2(n, k), by_blocks[k], "partitions by blocks", n, k);
        }
    }
    end_group("S(n, k) counts the partitions of n things in k blocks, all of them listed, up to n = 10");
}

static void test_methods(void) {
    uint64_t reference[MAX_ROWS + 1][32];
    for (int kind = FIRST_KIND; kind <= SECOND_KIND; kind++) {
        int largest = kind == FIRST_KIND ? FIRST_KIND_ROWS : SECOND_KIND_ROWS;
        for (int rows = 1; rows <= largest; rows++) {
            fill_triangle(kind, ITERATIVE, rows);
            memcpy(reference, triangle, sizeof triangle);
            for (int method = RECURSIVE; method <= MEMOISED; method++) {
                if (method == RECURSIVE && rows > RECURSIVE_ROWS) {
                    continue;
                }
                fill_triangle(kind, method, rows);
                for (int n = 1; n <= rows; n++) {
                    for (int k = 1; k <= n; k++) {
                        expect(triangle[n][k], reference[n][k], names[kind], n, k);
                    }
                }
            }
        }
    }
    end_group("the three methods fill the same triangle, for every number of rows they take");
}

static void test_calls(void) {
    uint64_t binomial[17][18] = {{1}};
    for (int n = 1; n <= 16; n++) {
        binomial[n][0] = 1;
        for (int k = 1; k <= n; k++) {
            binomial[n][k] = binomial[n - 1][k - 1] + binomial[n - 1][k];
        }
    }
    for (int kind = FIRST_KIND; kind <= SECOND_KIND; kind++) {
        for (int n = 0; n <= 16; n++) {
            for (int k = 0; k <= n; k++) {
                stirling_calls = 0;
                compute(kind, n, k);
                expect(stirling_calls, 2 * binomial[n][k] - 1, "calls", n, k);
            }
        }
        for (int rows = 1; rows <= FIRST_KIND_ROWS; rows++) {
            fill_triangle(kind, MEMOISED, rows);
            expect(stirling_calls, (uint64_t)(rows * (3 * rows - 1) / 2), "memoised calls", rows, kind);
        }
    }
    end_group("one value takes 2 C(n, k) - 1 plain calls; N rows take N (3N - 1) / 2 memoised ones");
}

static void test_identities(void) {
    fill_triangle(FIRST_KIND, ITERATIVE, FIRST_KIND_ROWS);
    uint64_t first[FIRST_KIND_ROWS + 1][32];
    memcpy(first, triangle, sizeof first);
    uint64_t factorial = 1;
    for (int n = 1; n <= 20; n++) {
        uint64_t sum = 0;
        factorial *= (uint64_t)n;
        for (int k = 1; k <= n; k++) {
            sum += first[n][k];
        }
        expect(sum, factorial, "row sum", n, 0);
        expect(first[n + 1][1], factorial, "c(n + 1, 1)", n, 0);
    }
    end_group("row n of the first kind adds up to n!, which is also c(n + 1, 1), up to n = 20");

    /* The Bell triangle: a row starts with the last number of the row above, and each next number is the
     * sum of the one before it and the one above that one. Row 1 is 1, and row n + 1 starts with Bell(n). */
    fill_triangle(SECOND_KIND, ITERATIVE, 25);
    uint64_t bell[27] = {1};
    for (int n = 1; n <= 25; n++) {
        uint64_t left = bell[n - 1], sum = 0;
        for (int i = 0; i < n; i++) {
            uint64_t above = bell[i];
            bell[i] = left;
            left += above;
        }
        bell[n] = left; /* bell now holds row n + 1 */
        for (int k = 1; k <= n; k++) {
            sum += triangle[n][k];
        }
        expect(sum, bell[0], "row sum", n, 0);
    }
    end_group(
        "row n of the second kind adds up to the Bell number of n, from the Bell triangle, up to n = 25");

    for (int n = 1; n <= 12; n++) {
        for (int m = 1; m <= 12; m++) {
            uint64_t sum = 0; /* modulo 2^64, so that the minus signs cancel */
            for (int k = m; k <= n; k++) {
                uint64_t term = triangle[n][k] * first[k][m];
                sum += (k - m) % 2 == 0 ? term : 0 - term;
            }
            expect(sum, n == m ? 1 : 0, "product of the triangles", n, m);
        }
    }
    end_group("with alternating signs, the two triangles are inverse matrices, up to 12 rows");
}

static void test_words(void) {
    for (int n = 0; n <= 15; n++) {
        for (int k = 0; k <= n + 1; k++) {
            if (n <= 13) {
                expect((uint64_t)stirling1_word(n, k), stirling1(n, k), "stirling1_word", n, k);
            }
            expect((uint64_t)stirling2_word(n, k), stirling2(n, k), "stirling2_word", n, k);
        }
    }
    end_group("the 32-bit routines agree with the 64-bit ones on every row that fits: 13 and 15");
}

static void test_format(void) {
    char buffer[GROUPED_SIZE];
    uint64_t value = 0;
    for (int step = 0; step < 64; step++) {
        char plain[32], without_commas[32];
        const char *grouped = format_grouped(value, buffer);
        size_t length = strlen(grouped), digits = 0;
        for (size_t i = 0; i < length; i++) {
            if ((length - i) % 4 != 0) {
                without_commas[digits++] = grouped[i];
            } else {
                expect((uint64_t)grouped[i], ',', "comma", step, (int)i);
            }
        }
        without_commas[digits] = '\0';
        snprintf(plain, sizeof plain, "%" PRIu64, value);
        expect((uint64_t)strcmp(plain, without_commas), 0, "digits", step, 0);
        value = value * 2 + 1; /* every number with all of its low bits set, up to 2^64 - 1 */
    }
    end_group("format_grouped writes the digits of printf, with a comma before each group of three");
}

int main(void) {
    test_known_rows();
    test_enumeration();
    test_methods();
    test_calls();
    test_identities();
    test_words();
    test_format();
    printf("\n%d groups passed, %d failed.\n", groups_passed, groups_failed);
    return groups_failed == 0 ? 0 : 1;
}
