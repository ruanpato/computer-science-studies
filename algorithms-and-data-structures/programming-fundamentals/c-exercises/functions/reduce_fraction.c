// Reduces a fraction by the greatest common divisor of its two numbers, which a recursive function finds. The
// program prints each call, further to the right the deeper it is.
#include "../input.h"

long greatest_common_divisor(long a, long b);
void print_calls(long a, long b, int depth);
void reduce(long *numerator, long *denominator);

int main(void) {
    long numerator, denominator;
    if (!read_number("Slices of pizza eaten:", 0, 1000000000, &numerator) ||
        !read_number("Slices in a whole pizza:", 1, 1000000000, &denominator))
        return 1;
    print_calls(numerator, denominator, 0);
    printf("%ld/%ld of a pizza", numerator, denominator);
    reduce(&numerator, &denominator);
    printf(" is %ld/%ld of a pizza\n", numerator, denominator);
    return 0;
}

// Euclid: what divides a and b is what divides b and the remainder of a by b.
long greatest_common_divisor(long a, long b) {
    if (b == 0)
        return a;
    return greatest_common_divisor(b, a % b);
}

// Shows the calls of greatest_common_divisor(a, b), one per line, with the same recursion.
void print_calls(long a, long b, int depth) {
    printf("%*sgcd(%ld, %ld)", 2 * depth, "", a, b);
    if (b == 0) {
        printf(" = %ld\n", a);
        return;
    }
    printf("\n");
    print_calls(b, a % b, depth + 1);
}

void reduce(long *numerator, long *denominator) {
    long divisor = greatest_common_divisor(*numerator, *denominator);
    *numerator /= divisor;
    *denominator /= divisor;
}
