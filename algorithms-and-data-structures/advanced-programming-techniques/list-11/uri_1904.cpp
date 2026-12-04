// Parity of a binomial coefficient: with p primes in the interval and d = |A - B| factors, there are
// C(d + p - 1, d) numbers, all written by the end of the game, so Alice wins when that count is odd. It is
// odd when d and p - 1 have no binary digit 1 in the same place (Kummer's theorem: adding them carries
// nothing). O(m log log m) for the sieve up to m, the largest of the two numbers.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

int main() {
    int a, b;
    scanf("%d %d", &a, &b);
    if (a == b) {
        puts("?");
        return 0;
    }
    if (a > b)
        swap(a, b);

    vector<bool> composite(b + 1, false);
    int primes = 0;
    for (int i = 2; i <= b; i++) {
        if (composite[i])
            continue;
        primes += i >= a;
        for (long long multiple = (long long)i * i; multiple <= b; multiple += i)
            composite[multiple] = true;
    }
    puts(primes > 0 && ((b - a) & (primes - 1)) == 0 ? "Alice" : "Bob");
    return 0;
}
