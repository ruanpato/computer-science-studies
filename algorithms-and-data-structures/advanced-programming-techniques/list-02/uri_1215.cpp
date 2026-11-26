#include <ctype.h>
#include <iostream>
#include <set>
#include <stdio.h>
#include <string.h>
#include <string>

using namespace std;

int main() {
    char word[212], current[212];
    int i, j;
    set<string> answer;
    memset(current, '\0', 212); // Clears the string

    while (scanf("%s", word) != EOF) {

        for (i = 0, j = 0; i <= (int)strlen(word); i++) {
            if (isalpha(word[i])) {                                     // If the character is a letter
                current[j] = (word[i] <= 90 ? word[i] += 32 : word[i]); // puts the letter in lower case
                j++;
            } else if (!(isalpha(word[i])) &&
                       j) { // If it is not a letter and the substring has at least one character
                answer.insert(current);
                memset(current, '\0', 212);
                j = 0; // Sets the length of the current word to 0
            }
        }
    }

    for (auto it = answer.begin(); it != answer.end(); it++) // An iterator to print the strings
        cout << *it << endl;

    return 0;
}