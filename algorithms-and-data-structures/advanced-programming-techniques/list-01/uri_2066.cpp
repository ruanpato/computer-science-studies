// Combinatorics: a number that ends in 0 is larger than its reverse. Among the numbers of k digits with both
// ends from 1 to 9, reversing pairs the smaller ones with the larger ones, so the answer is half of those
// that are not palindromes: (81 * 10^(k - 2) - 9 * 10^(ceil(k / 2) - 1)) / 2.
// O(k) for k digits.
#include <cstdio>

using namespace std;

long long power_of_ten(int exponent) {
    long long power = 1;
    while (exponent--)
        power *= 10;
    return power;
}

int main() {
    int digits;
    scanf("%d", &digits);

    long long count = 0; // A number of one digit is its own reverse
    if (digits > 1)
        count = (81 * power_of_ten(digits - 2) - 9 * power_of_ten((digits + 1) / 2 - 1)) / 2;
    printf("%lld\n", count);
    return 0;
}
