// Combinations modulo a prime: w walls fit in c squares in C(c, w) ways, and the one of today is not a
// change. Sums from the corner of the plan give the walls of a region, and factorials with their inverses
// give the combinations. O(s + log p) for a plan of s squares, and O(1) for each region.
#include <iostream>
#include <string>
#include <vector>

using namespace std;

const long long MOD = 1000000007;

long long power(long long value, long long exponent) {
    long long result = 1;
    for (; exponent > 0; exponent /= 2) {
        if (exponent % 2 == 1)
            result = result * value % MOD;
        value = value * value % MOD;
    }
    return result;
}

int main() {
    int rows, columns;
    cin >> rows >> columns;

    vector<vector<int>> walls(rows + 1, vector<int>(columns + 1, 0)); // From the corner
    for (int i = 1; i <= rows; i++) {
        string row;
        cin >> row;
        for (int j = 1; j <= columns; j++)
            walls[i][j] = walls[i - 1][j] + walls[i][j - 1] - walls[i - 1][j - 1] + (row[j - 1] == '#');
    }

    const int squares = rows * columns;
    vector<long long> factorial(squares + 1, 1), inverse(squares + 1);
    for (int i = 1; i <= squares; i++)
        factorial[i] = factorial[i - 1] * i % MOD;
    inverse[squares] = power(factorial[squares], MOD - 2);
    for (int i = squares; i > 0; i--)
        inverse[i - 1] = inverse[i] * i % MOD;

    int top, left, bottom, right;
    while (cin >> top >> left >> bottom >> right) {
        int size = (bottom - top + 1) * (right - left + 1);
        int inside =
            walls[bottom][right] - walls[top - 1][right] - walls[bottom][left - 1] + walls[top - 1][left - 1];
        long long ways = factorial[size] * inverse[inside] % MOD * inverse[size - inside] % MOD;
        cout << (ways + MOD - 1) % MOD << '\n';
    }
    return 0;
}
