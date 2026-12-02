// Unit tests of the functions list. Each program is included with its main() renamed, so that its functions
// can be called here.
#define main seconds_to_clock_main
#include "../../c-exercises/functions/seconds_to_clock.c"
#undef main
#define main number_classification_main
#include "../../c-exercises/functions/number_classification.c"
#undef main
#define main split_the_bill_main
#include "../../c-exercises/functions/split_the_bill.c"
#undef main
#define main swap_two_values_main
#include "../../c-exercises/functions/swap_two_values.c"
#undef main
#define main order_three_values_main
#include "../../c-exercises/functions/order_three_values.c"
#undef main
#define main array_statistics_main
#include "../../c-exercises/functions/array_statistics.c"
#undef main
#define main reduce_fraction_main
#include "../../c-exercises/functions/reduce_fraction.c"
#undef main
#define main pancake_tower_main
#include "../../c-exercises/functions/pancake_tower.c"
#undef main
#include "../check.h"

// Splitting and joining are inverses, and the parts stay inside a clock.
static void test_clock(void) {
    for (long total = 0; total < 100000; total += 7) {
        long hours, minutes, seconds;
        split_seconds(total, &hours, &minutes, &seconds);
        CHECK(minutes >= 0 && minutes < 60 && seconds >= 0 && seconds < 60);
        CHECK(join_seconds(hours, minutes, seconds) == total);
    }
}

// The perfect numbers below 10000 are 6, 28, 496 and 8128; a prime has only 1 as a proper divisor.
static void test_classification(void) {
    int perfect = 0;
    for (long number = 1; number < 10000; number++)
        perfect += strcmp(classification(number), "perfect") == 0;
    CHECK(perfect == 4);
    CHECK(strcmp(classification(8128), "perfect") == 0);
    CHECK(strcmp(classification(12), "abundant") == 0);
    CHECK(strcmp(classification(1), "deficient") == 0);
    CHECK(sum_of_proper_divisors(1) == 0);
    CHECK(sum_of_proper_divisors(97) == 1);
}

// No coin is lost or invented, and nobody pays two coins more than another.
static void test_bill(void) {
    for (long total = 1; total < 200; total++)
        for (long people = 1; people < 30; people++) {
            long missing;
            long each = share(total, people, &missing);
            CHECK(missing >= 0 && missing < people);
            CHECK(each * (people - missing) + (each + 1) * missing == total);
        }
    CHECK(tip(100, 10) == 10);
    CHECK(tip(101, 10) == 11);
    CHECK(tip(101, 0) == 0);
}

static void test_swap(void) {
    long a = 1, b = 2;
    swap(&a, &b);
    CHECK(a == 2 && b == 1);
    swap(&a, &a);
    CHECK(a == 2);
}

// Every way of writing three numbers from 1 to 3 ends up in order, with the same sum and product.
static void test_order(void) {
    for (int i = 0; i < 27; i++) {
        long a = i % 3 + 1, b = i / 3 % 3 + 1, c = i / 9 + 1;
        long sum = a + b + c, product = a * b * c;
        bool in_order = a <= b && b <= c;
        int swaps = order_three(&a, &b, &c);
        CHECK(a <= b && b <= c);
        CHECK(a + b + c == sum && a * b * c == product);
        CHECK(in_order == (swaps == 0) && swaps <= 3);
    }
}

static void test_statistics(void) {
    const long values[] = {4, -2, 10, 4};
    long smallest, largest;
    double mean;
    statistics(values, 4, &smallest, &largest, &mean);
    CHECK(smallest == -2 && largest == 10 && mean == 4.0);
    CHECK(count_above(values, 4, mean) == 1);
    statistics(values, 1, &smallest, &largest, &mean);
    CHECK(smallest == 4 && largest == 4 && mean == 4.0);
}

// Compares Euclid's algorithm with trying every divisor.
static void test_divisor(void) {
    for (long a = 0; a <= 60; a++)
        for (long b = 1; b <= 60; b++) {
            long tried = b;
            while (a % tried != 0 || b % tried != 0)
                tried--;
            CHECK(greatest_common_divisor(a, b) == tried);
            long numerator = a, denominator = b;
            reduce(&numerator, &denominator);
            CHECK(numerator * b == denominator * a);
            CHECK(greatest_common_divisor(numerator, denominator) == 1);
        }
}

static void test_pancakes(void) {
    for (int size = 0; size <= 20; size++)
        CHECK(moves_needed(size) == (1L << size) - 1);
}

int main(void) {
    test_clock();
    test_classification();
    test_bill();
    test_swap();
    test_order();
    test_statistics();
    test_divisor();
    test_pancakes();
    return report("functions list");
}
