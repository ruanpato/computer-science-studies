#include <bitset>
#include <iostream>
#include <string.h>
#include <vector>
#define MAX 2123456

using namespace std;
bitset<MAX> bs;                 // 10^7 To sieve Eratosthenes
int divisors[MAX], counts[MAX]; // Array of primes
void sieve_and_divisors();      // Sieve and divisor counts

int main() {
    int n;
    sieve_and_divisors();
    while (scanf("%d", &n) != EOF)
        printf("%d\n", counts[n]);

    return 0;
}

void sieve_and_divisors() {
    // Sieve
    int exponent, rest;
    bs.set();                              // Put all values to 1
    memset(divisors, 0, sizeof(divisors)); // Auxiliary array of divisors

    for (int i = 2; i < MAX; i++) {
        if (bs[i]) {         // if true
            divisors[i] = 2; // divisors = 2
            for (int j = i + i; j < MAX; j += i) {
                bs.reset(j);
                exponent = 0;
                rest = j;
                while (rest % i == 0)
                    rest /= i, exponent++;
                if (divisors[j] == 0)
                    divisors[j] = exponent + 1;
                else
                    divisors[j] *= (exponent + 1);
            }
        }
    }

    counts[0] = counts[1] = 0;
    for (int i = 2; i < MAX; i++) {
        counts[i] = counts[i - 1];
        if (bs[divisors[i]])
            counts[i]++;
    }
}