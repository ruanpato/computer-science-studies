#include <ctype.h>
#include <iostream>
#include <set>
#include <string>

using namespace std;

int main() {
    string word, current; // Grow with the word, of any length
    int i, j;
    set<string> answer;

    while (cin >> word) {

        for (i = 0, j = 0; i <= (int)word.size(); i++) {
            if (isalpha(word[i])) {                                   // If the character is a letter
                current += (word[i] <= 90 ? word[i] += 32 : word[i]); // puts the letter in lower case
                j++;
            } else if (!(isalpha(word[i])) &&
                       j) { // If it is not a letter and the substring has at least one character
                answer.insert(current);
                current.clear();
                j = 0; // Sets the length of the current word to 0
            }
        }
    }

    for (auto it = answer.begin(); it != answer.end(); it++) // An iterator to print the strings
        cout << *it << endl;

    return 0;
}