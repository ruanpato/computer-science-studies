// Edit distance with the usual table, kept to a band, while uri_2017.cpp goes by diagonals. A cell farther
// than k from the main diagonal has more than k edits, so each row has 2k + 1 cells, and one row is enough:
// before cell d changes, it and the next one still belong to the row above. O(k * n) for strings of n
// characters, always, while the diagonals stop at the answer.
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

string read_line() {
    string line;
    getline(cin, line);
    if (!line.empty() && line.back() == '\r')
        line.pop_back();
    return line;
}

// The edit distance between x and y, or limit + 1 when it is larger than the limit.
int edit_distance(const string &x, const string &y, int limit) {
    const int x_size = x.size(), y_size = y.size(), too_many = limit + 1;
    if (abs(x_size - y_size) > limit)
        return too_many;

    vector<int> row(2 * limit + 3, too_many); // Cell d is column i + d - limit - 1, and the two ends stay
    for (int j = 0; j <= min(limit, y_size); j++)
        row[limit + 1 + j] = j;
    for (int i = 1; i <= x_size; i++) {
        for (int d = 1; d <= 2 * limit + 1; d++) {
            int j = i + d - limit - 1;
            if (j < 0 || j > y_size)
                row[d] = too_many;
            else if (j == 0)
                row[d] = i;
            else
                row[d] = min({row[d] + (x[i - 1] != y[j - 1]), row[d + 1] + 1, row[d - 1] + 1, too_many});
        }
    }
    return row[limit + 1 + y_size - x_size];
}

int main() {
    ios::sync_with_stdio(false);
    string x = read_line();
    int limit = stoi(read_line());

    int closest = -1, smallest = limit + 1;
    for (int number = 1; number <= 5; number++) {
        int distance = edit_distance(x, read_line(), limit);
        if (distance < smallest) {
            smallest = distance;
            closest = number;
        }
    }
    cout << closest << "\n";
    if (closest != -1)
        cout << smallest << "\n";
    return 0;
}
