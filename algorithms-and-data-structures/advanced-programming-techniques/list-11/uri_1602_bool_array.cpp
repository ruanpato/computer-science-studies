#include <iostream>
#include <stdio.h>
#include <string.h>
#define MAX 2123456 // 2 * 10^6
bool is_prime[MAX];
int counts[MAX], divisors[MAX];
using namespace std;
// Sieve of Eratosthenes
void sieve();

int main() {
    int n;
    sieve();
    while (scanf("%d", &n) != EOF)
        printf("%d\n", counts[n]);
    // sieve();
    return 0;
}

void sieve() {
    int exponent, rest;
    memset(is_prime, true, sizeof(is_prime)); // Set all as prime

    // Sieve of Eratosthenes
    for (int i = 2; i * i <= MAX; i++)
        if (is_prime[i]) {
            divisors[i] = 2;
            for (int j = i * i; j <= MAX; j += i) {
                is_prime[j] = false; // x--;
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
    counts[1] = 0;
    for (int i = 2; i <= MAX; i++) {
        counts[i] = counts[i - 1];
        if (is_prime[divisors[i]])
            counts[i]++;
    }
}