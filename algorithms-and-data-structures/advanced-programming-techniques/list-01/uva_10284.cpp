// Simulation: the pieces are placed on an 8 x 8 board, each one marks the squares it attacks, and the empty
// squares without a mark are counted.
// O(1) for each board: at most 64 pieces with at most 27 squares each.
#include <cctype>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

struct Move {
    int row, column;
};

const vector<Move> STRAIGHT = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
const vector<Move> DIAGONAL = {{-1, -1}, {-1, 1}, {1, -1}, {1, 1}};
const vector<Move> KNIGHT = {{-2, -1}, {-2, 1}, {-1, -2}, {-1, 2}, {1, -2}, {1, 2}, {2, -1}, {2, 1}};

struct Board {
    char piece[8][8] = {}; // 0 is an empty square
    bool attacked[8][8] = {};

    // Marks the squares in each direction, up to the first piece, which is attacked too
    void attack(int row, int column, const vector<Move> &moves, int reach) {
        for (Move move : moves) {
            int r = row, c = column;
            for (int step = 0; step < reach; step++) {
                r += move.row;
                c += move.column;
                if (r < 0 || r > 7 || c < 0 || c > 7)
                    break;
                attacked[r][c] = true;
                if (piece[r][c] != 0)
                    break;
            }
        }
    }
};

void place(Board &board, const string &fen) {
    int row = 0, column = 0;
    for (char symbol : fen) {
        if (symbol == '/') {
            row++;
            column = 0;
        } else if (isdigit((unsigned char)symbol)) {
            column += symbol - '0';
        } else {
            board.piece[row][column++] = symbol;
        }
    }
}

int safe_empty_squares(const string &fen) {
    Board board;
    place(board, fen);

    for (int row = 0; row < 8; row++) {
        for (int column = 0; column < 8; column++) {
            switch (board.piece[row][column]) {
            case 'P': // The white pawns go up the board, to the rows read first
                board.attack(row, column, {{-1, -1}, {-1, 1}}, 1);
                break;
            case 'p':
                board.attack(row, column, {{1, -1}, {1, 1}}, 1);
                break;
            case 'N':
            case 'n':
                board.attack(row, column, KNIGHT, 1);
                break;
            case 'B':
            case 'b':
                board.attack(row, column, DIAGONAL, 7);
                break;
            case 'R':
            case 'r':
                board.attack(row, column, STRAIGHT, 7);
                break;
            case 'Q':
            case 'q':
                board.attack(row, column, STRAIGHT, 7);
                board.attack(row, column, DIAGONAL, 7);
                break;
            case 'K':
            case 'k':
                board.attack(row, column, STRAIGHT, 1);
                board.attack(row, column, DIAGONAL, 1);
                break;
            }
        }
    }

    int safe = 0;
    for (int row = 0; row < 8; row++) {
        for (int column = 0; column < 8; column++)
            safe += board.piece[row][column] == 0 && !board.attacked[row][column];
    }
    return safe;
}

int main() {
    string fen;
    while (cin >> fen)
        cout << safe_empty_squares(fen) << '\n';
    return 0;
}
