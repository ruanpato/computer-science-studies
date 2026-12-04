// Segment tree over the places where T occurs, with the fewest and the most mismatches of each stretch. To
// invert the case of a whole occurrence turns m mismatches into |T| - m, which swaps the two numbers and can
// wait at the nodes that cover the selection. The occurrences cut by an end of the selection, fewer than |T|
// at each one, are counted again, with a Fenwick tree that tells how often each letter was inverted.
// O((p + n t^2) log p) for a text of p letters, n selections and t letters in T.
#include <algorithm>
#include <cctype>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

const int NONE = 1000; // Farther from zero than any count, where there is no occurrence

struct Occurrences {
    int word; // Letters of T
    vector<int> fewest, most;
    vector<bool> inverted; // Waiting for the children

    Occurrences(int size, int word)
        : word(word), fewest(4 * size, NONE), most(4 * size, -NONE), inverted(4 * size, false) {}

    void turn(int node) {
        swap(fewest[node], most[node]);
        fewest[node] = word - fewest[node];
        most[node] = word - most[node];
        inverted[node] = !inverted[node];
    }

    void push(int node) {
        if (inverted[node]) {
            turn(2 * node);
            turn(2 * node + 1);
            inverted[node] = false;
        }
    }

    void pull(int node) {
        fewest[node] = min(fewest[2 * node], fewest[2 * node + 1]);
        most[node] = max(most[2 * node], most[2 * node + 1]);
    }

    void set(int node, int first, int last, int place, int mismatches) {
        if (first == last) {
            fewest[node] = most[node] = mismatches;
            return;
        }
        push(node);
        int middle = (first + last) / 2;
        if (place <= middle)
            set(2 * node, first, middle, place, mismatches);
        else
            set(2 * node + 1, middle + 1, last, place, mismatches);
        pull(node);
    }

    int ask_and_invert(int node, int first, int last, int from, int to) { // The most mismatches before it
        if (from > last || to < first)
            return -NONE;
        if (from <= first && last <= to) {
            int answer = most[node];
            turn(node);
            return answer;
        }
        push(node);
        int middle = (first + last) / 2;
        int left = ask_and_invert(2 * node, first, middle, from, to);
        int right = ask_and_invert(2 * node + 1, middle + 1, last, from, to);
        pull(node);
        return max(left, right);
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int selections;
    string word, post;

    while (cin >> selections >> word >> post) {
        const int size = post.size(), letters = word.size();
        vector<bool> occurs(size, false);
        for (int start = 0; start + letters <= size; start++) {
            occurs[start] = true;
            for (int k = 0; k < letters; k++)
                occurs[start] = occurs[start] && tolower(post[start + k]) == tolower(word[k]);
        }

        vector<int> inversions(size + 1, 0); // Fenwick tree of where the inversions begin and end
        auto invert = [&](int place) {
            for (int i = place + 1; i <= size; i += i & -i)
                inversions[i] ^= 1;
        };
        auto inverted = [&](int place) {
            int odd = 0;
            for (int i = place + 1; i > 0; i -= i & -i)
                odd ^= inversions[i];
            return odd;
        };

        Occurrences tree(size, letters);
        auto count_again = [&](int start) {
            if (!occurs[start])
                return;
            int mismatches = 0;
            for (int k = 0; k < letters; k++)
                mismatches += (post[start + k] != word[k]) != (inverted(start + k) == 1);
            tree.set(1, 0, size - 1, start, mismatches);
        };
        for (int start = 0; start < size; start++)
            count_again(start);

        while (selections--) {
            int left, right;
            cin >> left >> right;
            left--, right--;
            const int last_whole = right - letters + 1;
            int answer = -NONE;
            if (left <= last_whole)
                answer = tree.ask_and_invert(1, 0, size - 1, left, last_whole);
            cout << max(answer, -1) << '\n';

            invert(left);
            invert(right + 1);
            for (int start = max(0, left - letters + 1); start < left; start++)
                count_again(start);
            for (int start = max(left, last_whole + 1); start <= right; start++)
                count_again(start);
        }
    }
    return 0;
}
