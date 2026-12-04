// Maximum bipartite matching with Hopcroft and Karp's algorithm. The pawns cut each row and each column into
// stretches, and a rook takes the stretch of its row and the one of its column, so the squares are the edges
// between the two kinds of stretches.
// O(n^3) for a board of n x n: up to n^2 squares, and O(n) rounds over all of them.
#include <iostream>
#include <queue>
#include <string>
#include <vector>

using namespace std;

struct Matching {
    vector<vector<int>> crosses; // The column stretches that each row stretch crosses
    vector<int> column_of, row_of, level;

    Matching(int rows, int columns) : crosses(rows), column_of(rows, -1), row_of(columns, -1), level(rows) {}

    bool find_levels() { // Whether some augmenting path is left
        queue<int> pending;
        for (int row = 0; row < (int)crosses.size(); row++) {
            level[row] = column_of[row] == -1 ? 0 : -1;
            if (level[row] == 0)
                pending.push(row);
        }
        bool free_column = false;
        while (!pending.empty()) {
            int row = pending.front();
            pending.pop();
            for (int column : crosses[row]) {
                int next = row_of[column];
                if (next == -1) {
                    free_column = true;
                } else if (level[next] == -1) {
                    level[next] = level[row] + 1;
                    pending.push(next);
                }
            }
        }
        return free_column;
    }

    bool place(int row) {
        for (int column : crosses[row]) {
            int next = row_of[column];
            if (next == -1 || (level[next] == level[row] + 1 && place(next))) {
                column_of[row] = column;
                row_of[column] = row;
                return true;
            }
        }
        level[row] = -1; // Nothing here for the rest of the round
        return false;
    }

    int maximum() {
        int total = 0;
        while (find_levels())
            for (int row = 0; row < (int)crosses.size(); row++)
                if (column_of[row] == -1 && place(row))
                    total++;
        return total;
    }
};

int main() {
    int size;

    while (cin >> size) {
        vector<string> board(size);
        for (string &row : board)
            cin >> row;

        vector<vector<int>> in_row(size, vector<int>(size)), in_column = in_row;
        int rows = 0, columns = 0;
        for (int i = 0; i < size; i++) {
            for (int j = 0; j < size; j++) {
                in_row[i][j] = j > 0 && board[i][j - 1] == '.' ? in_row[i][j - 1] : rows++;
                in_column[i][j] = i > 0 && board[i - 1][j] == '.' ? in_column[i - 1][j] : columns++;
            }
        }
        Matching rooks(rows, columns);
        for (int i = 0; i < size; i++)
            for (int j = 0; j < size; j++)
                if (board[i][j] == '.')
                    rooks.crosses[in_row[i][j]].push_back(in_column[i][j]);
        cout << rooks.maximum() << '\n';
    }
    return 0;
}
