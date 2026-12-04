// Ad hoc: the letters fill a K x K table row by row. Reading it backwards gives the sentence when the letters
// are a palindrome, and reading it by columns when the table equals its transpose; both together give the
// fourth reading.
// O(n) for a sentence of n characters.
#include <cctype>
#include <iostream>
#include <string>

using namespace std;

int magic_side(const string &letters) { // 0 when the sentence is not a magic square palindrome
    int size = letters.size(), side = 0;
    while (side * side < size)
        side++;
    if (side * side != size)
        return 0;

    for (int row = 0; row < side; row++) {
        for (int column = 0; column < side; column++) {
            int position = row * side + column;
            if (letters[position] != letters[size - 1 - position] ||
                letters[position] != letters[column * side + row])
                return 0;
        }
    }
    return side;
}

int main() {
    int cases;
    string sentence;
    cin >> cases >> ws;

    for (int number = 1; number <= cases && getline(cin, sentence); number++) {
        string letters;
        for (char character : sentence) {
            if (isalpha((unsigned char)character))
                letters += character;
        }

        cout << "Case #" << number << ":\n";
        int side = magic_side(letters);
        if (side == 0)
            cout << "No magic :(\n";
        else
            cout << side << '\n';
    }
    return 0;
}
