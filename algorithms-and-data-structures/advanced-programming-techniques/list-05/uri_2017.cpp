// Edit distance by diagonals. A cell of the usual table compares the first i characters of x with the first j
// of y, and what matters is how far each diagonal j - i gets with e edits: from e - 1 edits on it or on a
// neighbour, and then through every equal character. The answer is the first e that gets to the last cell,
// and e stops at k.
// O(k * n) for strings of n characters, since no diagonal goes back.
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
    const int x_size = x.size(), y_size = y.size();
    if (abs(x_size - y_size) > limit)
        return limit + 1;

    const int nowhere = -2, centre = limit + 1;
    vector<int> reach(2 * limit + 3, nowhere), next = reach; // How many characters of x each diagonal took
    for (int edits = 0; edits <= limit; edits++) {
        for (int diagonal = -edits; diagonal <= edits; diagonal++) {
            int d = centre + diagonal;
            int i = 0;
            if (edits > 0)
                i = max({reach[d] + 1, reach[d - 1], reach[d + 1] + 1}); // Substitute, insert, delete
            i = min({i, x_size, y_size - diagonal});
            if (i < 0 || i + diagonal < 0) {
                next[d] = nowhere;
                continue;
            }
            while (i < x_size && i + diagonal < y_size && x[i] == y[i + diagonal])
                i++;
            next[d] = i;
            if (i == x_size && i + diagonal == y_size)
                return edits;
        }
        swap(reach, next);
    }
    return limit + 1;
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
