// Trie with counts: past the first letter, a word needs a key wherever the telephone has more than one way to
// go, that is, after each prefix that has two next letters, or that is a word and has one. Every word that
// goes on from such a prefix pays that key.
// O(26 s) for s letters in the dictionary, since a node keeps its children in a list.
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

struct Node {
    char letter;
    int next;         // The next child of the same parent, or 0
    int child = 0;    // The first child, or 0
    int children = 0; // How many there are
    int going_on = 0; // Words that have this prefix and more letters
    bool word = false;
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int size;

    while (cin >> size) {
        vector<Node> trie = {{0, 0}};
        for (int i = 0; i < size; i++) {
            string word;
            cin >> word;
            int node = 0;
            for (char letter : word) {
                trie[node].going_on++;
                int child = trie[node].child;
                while (child != 0 && trie[child].letter != letter)
                    child = trie[child].next;
                if (child == 0) {
                    child = trie.size();
                    trie.push_back({letter, trie[node].child});
                    trie[node].child = child;
                    trie[node].children++;
                }
                node = child;
            }
            trie[node].word = true;
        }

        long long keys = size; // The first letter of each word
        for (size_t node = 1; node < trie.size(); node++)
            if (trie[node].children + trie[node].word > 1)
                keys += trie[node].going_on;
        cout << fixed << setprecision(2) << (double)keys / size << '\n';
    }
    return 0;
}
