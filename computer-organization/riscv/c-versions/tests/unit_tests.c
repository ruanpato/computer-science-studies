/* Unit tests of the C routines. Each group compares a routine with a reference written another way: the
 * product of the C operator, the length that snprintf gives, an iterative factorial and Fibonacci, a plain
 * scan for the minimum and qsort for the sort, over fixed and pseudo-random inputs. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../arithmetic.h"
#include "../array.h"
#include "../io.h"
#include "../recursion.h"

static int group_failures, groups_passed, groups_failed;

/* xorshift32: the same pseudo-random numbers on every run and every system. */
static uint32_t random_state = 0x92d68ca2u;
static uint32_t next_random(void) {
    random_state ^= random_state << 13;
    random_state ^= random_state >> 17;
    random_state ^= random_state << 5;
    return random_state;
}

static void expect(long long got, long long expected, const char *what) {
    if (got != expected) {
        if (group_failures < 5) {
            printf("        | %s: got %lld, expected %lld\n", what, got, expected);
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

static int compare_ints(const void *a, const void *b) {
    int32_t x = *(const int32_t *)a, y = *(const int32_t *)b;
    return (x > y) - (x < y);
}

static int32_t random_value(void) {
    /* Half of the values in a small range, so that arrays have repeats; the rest over all 32 bits. */
    uint32_t r = next_random();
    return (r & 1u) ? (int32_t)(r % 21) - 10 : (int32_t)next_random();
}

static void test_multiply(void) {
    const int32_t edges[] = {0, 1, -1, 2, 13, 11, 65536, 46341, INT32_MAX, INT32_MIN};
    int count = (int)(sizeof edges / sizeof edges[0]);
    char what[64];
    for (int i = 0; i < count; i++) {
        for (int j = 0; j < count; j++) {
            snprintf(what, sizeof what, "%d x %d", (int)edges[i], (int)edges[j]);
            expect(multiply(edges[i], edges[j]), (int32_t)((uint32_t)edges[i] * (uint32_t)edges[j]), what);
        }
    }
    for (int i = 0; i < 100000; i++) {
        int32_t a = (int32_t)next_random(), b = (int32_t)next_random();
        snprintf(what, sizeof what, "%d x %d", (int)a, (int)b);
        expect(multiply(a, b), (int32_t)((uint32_t)a * (uint32_t)b), what);
    }
    end_group("multiply agrees with the C product modulo 2^32 on 100 edge pairs and 100000 random ones");
}

static void test_digit_count(void) {
    const int32_t edges[] = {0, 9, 10, -1, -9, -10, 99, 100, 999999999, 999999999 + 1, INT32_MAX, INT32_MIN};
    char text[16], what[64];
    for (int i = 0; i < (int)(sizeof edges / sizeof edges[0]) + 100000; i++) {
        int32_t value = i < (int)(sizeof edges / sizeof edges[0]) ? edges[i] : (int32_t)next_random();
        snprintf(what, sizeof what, "digit_count(%d)", (int)value);
        expect(digit_count(value), snprintf(text, sizeof text, "%d", (int)value), what);
    }
    end_group("digit_count agrees with the length snprintf writes, sign included");
}

static void test_recursion(void) {
    char what[64];
    int32_t product = 1;
    for (int32_t n = 0; n <= 12; n++) {
        product *= n > 1 ? n : 1;
        snprintf(what, sizeof what, "factorial(%d)", (int)n);
        expect(factorial(n), product, what);
    }
    end_group("factorial agrees with a loop for n from 0 to 12");

    int32_t fib[26] = {0, 1};
    for (int n = 2; n < 26; n++) {
        fib[n] = fib[n - 1] + fib[n - 2];
    }
    for (int32_t n = 0; n <= 24; n++) {
        fib_calls = 0;
        snprintf(what, sizeof what, "fibonacci(%d)", (int)n);
        expect(fibonacci(n), fib[n], what);
        snprintf(what, sizeof what, "calls of fibonacci(%d)", (int)n);
        expect(fib_calls, 2LL * fib[n + 1] - 1, what);
    }
    end_group("fibonacci agrees with a loop, in 2 fib(n + 1) - 1 calls, for n from 0 to 24");
}

static void test_arrays(void) {
    int32_t values[32], copy[32];
    char what[64];
    for (int round = 0; round < 2000; round++) {
        int n = 1 + (int)(next_random() % 32);
        for (int i = 0; i < n; i++) {
            values[i] = random_value();
        }
        int32_t minimum;
        int index = min_index(values, n, &minimum);
        int first = 0;
        for (int i = 1; i < n; i++) {
            if (values[i] < values[first]) {
                first = i;
            }
        }
        snprintf(what, sizeof what, "round %d, index", round);
        expect(index, first, what);
        snprintf(what, sizeof what, "round %d, value", round);
        expect(minimum, values[first], what);
    }
    end_group("min_index finds the first smallest value of 2000 random arrays");

    for (int round = 0; round < 2000; round++) {
        int n = 1 + (int)(next_random() % 32);
        for (int i = 0; i < n; i++) {
            values[i] = random_value();
        }
        memcpy(copy, values, sizeof values);
        int i = (int)(next_random() % (uint32_t)n), j = (int)(next_random() % (uint32_t)n);
        swap(values, i, j);
        for (int k = 0; k < n; k++) {
            snprintf(what, sizeof what, "round %d, position %d", round, k);
            expect(values[k], copy[k == i ? j : k == j ? i : k], what);
        }
    }
    end_group("swap exchanges two positions of 2000 random arrays and leaves the rest");

    for (int round = 0; round < 2000; round++) {
        int n = (int)(next_random() % 33);
        for (int i = 0; i < n; i++) {
            values[i] = random_value();
        }
        memcpy(copy, values, sizeof values);
        selection_sort(values, n);
        qsort(copy, (size_t)n, sizeof copy[0], compare_ints);
        for (int k = 0; k < n; k++) {
            snprintf(what, sizeof what, "round %d, position %d", round, k);
            expect(values[k], copy[k], what);
        }
    }
    end_group("selection_sort agrees with qsort on 2000 random arrays of 0 to 32 values");
}

int main(void) {
    test_multiply();
    test_digit_count();
    test_recursion();
    test_arrays();
    printf("\n%d groups passed, %d failed.\n", groups_passed, groups_failed);
    return groups_failed == 0 ? 0 : 1;
}
