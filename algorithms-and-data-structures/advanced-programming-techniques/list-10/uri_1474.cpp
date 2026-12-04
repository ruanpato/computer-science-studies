// Linear recurrence with the power of a matrix: a line of n pieces of five metres ends in a minibus, after a
// line of n - 1, or in a bus, after a line of n - 2, so f(n) = K f(n - 1) + L f(n - 2). The power n of the
// matrix ((K, L), (1, 0)) has f(n) in its first position.
// O(log N).
#include <array>
#include <iomanip>
#include <iostream>

using namespace std;

const long long MOD = 1000000;

using Matrix = array<array<long long, 2>, 2>;

Matrix multiply(const Matrix &a, const Matrix &b) {
    Matrix product{};
    for (int i = 0; i < 2; i++)
        for (int j = 0; j < 2; j++)
            for (int k = 0; k < 2; k++)
                product[i][j] = (product[i][j] + a[i][k] * b[k][j]) % MOD;
    return product;
}

int main() {
    long long length, minibus_colours, bus_colours;

    while (cin >> length >> minibus_colours >> bus_colours) {
        Matrix step = {{{minibus_colours % MOD, bus_colours % MOD}, {1, 0}}}, power = {{{1, 0}, {0, 1}}};
        for (long long n = length / 5; n > 0; n /= 2) {
            if (n % 2 == 1)
                power = multiply(power, step);
            step = multiply(step, step);
        }
        cout << setw(6) << setfill('0') << power[0][0] << '\n';
    }
    return 0;
}
