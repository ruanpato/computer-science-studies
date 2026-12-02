// Compares each number with the sum of its proper divisors, with one function for each question: which
// numbers divide it, how much they add up to, and what that makes of the number.
#include "../input.h"

bool divides(long divisor, long number);
long sum_of_proper_divisors(long number);
const char *classification(long number);
void print_classification(long number);

int main(void) {
    long number;
    while (read_number("Type a number, or 0 to stop:", 0, 1000000, &number)) {
        if (number == 0)
            return 0;
        print_classification(number);
    }
    return 1;
}

bool divides(long divisor, long number) {
    return number % divisor == 0;
}

long sum_of_proper_divisors(long number) {
    long sum = 0;
    for (long divisor = 1; divisor <= number / 2; divisor++)
        if (divides(divisor, number))
            sum += divisor;
    return sum;
}

const char *classification(long number) {
    long sum = sum_of_proper_divisors(number);
    if (sum < number)
        return "deficient";
    if (sum > number)
        return "abundant";
    return "perfect";
}

void print_classification(long number) {
    printf("%ld is %s: its proper divisors add up to %ld\n", number, classification(number),
           sum_of_proper_divisors(number));
}
