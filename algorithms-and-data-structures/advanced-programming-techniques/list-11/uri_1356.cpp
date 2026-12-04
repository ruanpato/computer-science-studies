// Fenwick tree modulo a prime: the byte at position i is kept as f(i) B^(L - i), so the sum from I to J is
// the hash with J - L more factors B than it should have, and a power of the inverse of B takes them away.
// O((L + N) log L) for L bytes and N commands.
#include <cstdio>
#include <vector>

using namespace std;

int main() {
    long long base, prime;
    int length, commands;

    while (scanf("%lld %lld %d %d", &base, &prime, &length, &commands) == 4 && base != 0) {
        long long inverse = 1, square = base;
        for (long long exponent = prime - 2; exponent > 0; exponent /= 2) {
            if (exponent % 2 == 1)
                inverse = inverse * square % prime;
            square = square * square % prime;
        }
        vector<long long> power(length + 1, 1), inverse_power(length + 1, 1);
        for (int i = 1; i <= length; i++) {
            power[i] = power[i - 1] * base % prime;
            inverse_power[i] = inverse_power[i - 1] * inverse % prime;
        }

        vector<long long> tree(length + 1, 0), bytes(length + 1, 0);
        auto sum = [&](int last) { // Of the positions from 1 to last
            long long total = 0;
            for (int i = last; i > 0; i -= i & -i)
                total += tree[i];
            return total % prime;
        };
        while (commands--) {
            char kind;
            int a, b;
            scanf(" %c %d %d", &kind, &a, &b);
            if (kind == 'E') {
                long long change = (b - bytes[a] + prime) * power[length - a] % prime;
                bytes[a] = b;
                for (int i = a; i <= length; i += i & -i)
                    tree[i] = (tree[i] + change) % prime;
            } else {
                long long part = (sum(b) - sum(a - 1) + prime) % prime;
                printf("%lld\n", part * inverse_power[length - b] % prime);
            }
        }
        puts("-");
    }
    return 0;
}
