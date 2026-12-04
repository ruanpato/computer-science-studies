// Permutations with repetition, modulo a prime: n letters have n! orders, and each letter that appears c
// times makes c! of them the same. The division is a product by the inverse, which is the power p - 2. O(n +
// log p) for a word of n letters.
#include <iostream>
#include <string>
#include <vector>

using namespace std;

const long long MOD = 1000000007;

long long inverse(long long value) {
    long long result = 1;
    for (long long exponent = MOD - 2; exponent > 0; exponent /= 2) {
        if (exponent % 2 == 1)
            result = result * value % MOD;
        value = value * value % MOD;
    }
    return result;
}

int main() {
    string word;

    while (cin >> word) {
        vector<int> times(256, 0);
        long long orders = 1, same = 1;
        for (size_t i = 0; i < word.size(); i++) {
            orders = orders * (i + 1) % MOD;
            same = same * ++times[(unsigned char)word[i]] % MOD;
        }
        cout << orders * inverse(same) % MOD << '\n';
    }
    return 0;
}
