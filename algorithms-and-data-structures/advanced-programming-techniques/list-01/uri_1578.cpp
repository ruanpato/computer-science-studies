// Input and output: each value is squared, and the widest square of a column gives the width of the column.
// The largest square is (2^32 - 1)^2, which fits in an unsigned integer of 64 bits.
// O(m^2) for a matrix of m rows and m columns.
#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

using namespace std;

int main() {
    int matrices;
    scanf("%d", &matrices);

    for (int number = 4; number < matrices + 4; number++) { // The first three were squared by hand
        int size;
        scanf("%d", &size);
        vector<vector<string>> squares(size, vector<string>(size));
        vector<size_t> width(size, 0);
        for (int i = 0; i < size; i++) {
            for (int j = 0; j < size; j++) {
                unsigned long long value;
                scanf("%llu", &value);
                squares[i][j] = to_string(value * value);
                width[j] = max(width[j], squares[i][j].size());
            }
        }

        if (number > 4)
            printf("\n");
        printf("Quadrado da matriz #%d:\n", number);
        for (int i = 0; i < size; i++) {
            for (int j = 0; j < size; j++)
                printf("%s%*s", j ? " " : "", (int)width[j], squares[i][j].c_str());
            printf("\n");
        }
    }
    return 0;
}
