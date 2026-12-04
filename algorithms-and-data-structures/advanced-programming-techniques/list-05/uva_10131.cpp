// Dynamic programming: with the elephants in order of weight, the longest sequence that ends at each one is
// one more than the longest that ends at a lighter one with a higher IQ. The answer is read backwards through
// the elephant that came before each.
// O(n^2) for n elephants, at most 10^6 comparisons / 2.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

struct Elephant {
    int number, weight, iq;
};

int main() {
    vector<Elephant> elephants;
    int weight, iq;

    while (scanf("%d %d", &weight, &iq) == 2)
        elephants.push_back({(int)elephants.size() + 1, weight, iq});

    stable_sort(elephants.begin(), elephants.end(),
                [](const Elephant &a, const Elephant &b) { return a.weight < b.weight; });

    int size = elephants.size(), best = -1;
    vector<int> length(size, 1), previous(size, -1);
    for (int i = 0; i < size; i++) {
        for (int j = 0; j < i; j++) {
            if (elephants[j].weight < elephants[i].weight && elephants[j].iq > elephants[i].iq &&
                length[j] + 1 > length[i]) {
                length[i] = length[j] + 1;
                previous[i] = j;
            }
        }
        if (best == -1 || length[i] > length[best])
            best = i;
    }

    vector<int> sequence;
    for (int i = best; i != -1; i = previous[i])
        sequence.push_back(elephants[i].number);
    reverse(sequence.begin(), sequence.end());

    printf("%d\n", (int)sequence.size());
    for (int number : sequence)
        printf("%d\n", number);
    return 0;
}
