// Divide and conquer: a region is one symbol when all its bits are equal, and otherwise a D and its quarters.
// The two directions follow the same recursion, one writing the symbols and the other reading them.
// O(n log n) for n bits: each level of the division looks at every bit once, and there are O(log n) levels.
#include <iostream>
#include <string>
#include <vector>

using namespace std;

const int LINE_WIDTH = 50;

struct Region {
    int top, left, rows, columns;

    // The quarters that have some bit, in the order of the problem; the first ones take the odd row or column
    vector<Region> quarters() const {
        int upper = (rows + 1) / 2, leftmost = (columns + 1) / 2;
        vector<Region> parts;
        for (Region part :
             {Region{top, left, upper, leftmost}, Region{top, left + leftmost, upper, columns - leftmost},
              Region{top + upper, left, rows - upper, leftmost},
              Region{top + upper, left + leftmost, rows - upper, columns - leftmost}}) {
            if (part.rows > 0 && part.columns > 0)
                parts.push_back(part);
        }
        return parts;
    }
};

bool is_uniform(const vector<string> &bits, const Region &region) {
    for (int row = region.top; row < region.top + region.rows; row++) {
        for (int column = region.left; column < region.left + region.columns; column++) {
            if (bits[row][column] != bits[region.top][region.left])
                return false;
        }
    }
    return true;
}

void compress(const vector<string> &bits, const Region &region, string &symbols) {
    if (is_uniform(bits, region)) {
        symbols += bits[region.top][region.left];
        return;
    }
    symbols += 'D';
    for (const Region &quarter : region.quarters())
        compress(bits, quarter, symbols);
}

void expand(vector<string> &bits, const Region &region) { // Reads the symbols of the region
    char symbol;
    cin >> symbol;
    if (symbol == 'D') {
        for (const Region &quarter : region.quarters())
            expand(bits, quarter);
        return;
    }
    for (int row = region.top; row < region.top + region.rows; row++)
        bits[row].replace(region.left, region.columns, region.columns, symbol);
}

int main() {
    char format;
    int rows, columns;

    while (cin >> format && format != '#') {
        cin >> rows >> columns;
        Region whole{0, 0, rows, columns};
        vector<string> bits(rows, string(columns, '0'));
        string output;

        if (format == 'B') {
            for (string &row : bits) {
                for (char &bit : row)
                    cin >> bit;
            }
            compress(bits, whole, output);
        } else {
            expand(bits, whole);
            for (const string &row : bits)
                output += row;
        }

        cout << (format == 'B' ? 'D' : 'B');
        for (int size : {rows, columns}) {
            cout.width(4);
            cout << size;
        }
        cout << '\n';
        for (size_t start = 0; start < output.size(); start += LINE_WIDTH)
            cout << output.substr(start, LINE_WIDTH) << '\n';
    }
    return 0;
}
