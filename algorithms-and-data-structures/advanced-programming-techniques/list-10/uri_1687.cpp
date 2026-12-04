// Walks in a graph with the power of a matrix. A finger goes straight from a point to another when the gcd of
// the two distances is 1. Points that a turn or a reflection of the grid takes to each other start the same
// number of patterns, so each such class is one row: 36 of them for a grid of 15 x 15, instead of 225.
// O(c^3 log P) for c classes, with c close to N^2 / 8.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <numeric>
#include <utility>
#include <vector>

using namespace std;

const long long MOD = 1300031;

using Matrix = vector<vector<long long>>;

int main() {
    int size, points;

    while (scanf("%d %d", &size, &points) == 2 && size != 0) {
        map<pair<int, int>, int> classes;
        vector<pair<int, int>> example; // A point of each class
        vector<long long> members;
        vector<vector<int>> class_of(size, vector<int>(size));
        for (int row = 0; row < size; row++) {
            for (int column = 0; column < size; column++) {
                int a = min(row, size - 1 - row), b = min(column, size - 1 - column);
                auto [found, added] = classes.insert({{min(a, b), max(a, b)}, (int)example.size()});
                if (added) {
                    example.push_back({row, column});
                    members.push_back(0);
                }
                class_of[row][column] = found->second;
                members[found->second]++;
            }
        }

        const int count = example.size();
        Matrix step(count, vector<long long>(count, 0)); // From a point of a class to the points of another
        for (int i = 0; i < count; i++)
            for (int row = 0; row < size; row++)
                for (int column = 0; column < size; column++)
                    if (gcd(abs(row - example[i].first), abs(column - example[i].second)) == 1)
                        step[i][class_of[row][column]]++;

        vector<long long> patterns(count, 1); // With one point, from a point of each class
        for (int left = points - 1; left > 0; left /= 2) {
            if (left % 2 == 1) {
                vector<long long> next(count, 0);
                for (int i = 0; i < count; i++)
                    for (int j = 0; j < count; j++)
                        next[i] = (next[i] + step[i][j] * patterns[j]) % MOD;
                patterns = next;
            }
            Matrix square(count, vector<long long>(count, 0));
            for (int i = 0; i < count; i++)
                for (int k = 0; k < count; k++)
                    for (int j = 0; j < count; j++)
                        square[i][j] = (square[i][j] + step[i][k] * step[k][j]) % MOD;
            step = square;
        }

        long long total = 0;
        for (int i = 0; i < count; i++)
            total = (total + members[i] * patterns[i]) % MOD;
        printf("%lld\n", total);
    }
    return 0;
}
