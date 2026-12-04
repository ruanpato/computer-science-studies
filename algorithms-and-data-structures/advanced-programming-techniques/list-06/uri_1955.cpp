// Two colours, by breadth-first search. Two orcas without a dialect in common have to be in different tanks,
// so the question is whether the graph of these pairs has a colouring with two colours.
// O(n^2) for n orcas.
#include <cstdio>
#include <queue>
#include <vector>

using namespace std;

bool has_two_colours(const vector<vector<char>> &share) {
    const int size = share.size();
    vector<int> tank(size, -1);
    for (int start = 0; start < size; start++) {
        if (tank[start] != -1)
            continue;
        queue<int> next;
        tank[start] = 0;
        next.push(start);
        while (!next.empty()) {
            int orca = next.front();
            next.pop();
            for (int other = 0; other < size; other++) {
                if (other == orca || share[orca][other])
                    continue;
                if (tank[other] == -1) {
                    tank[other] = 1 - tank[orca];
                    next.push(other);
                } else if (tank[other] == tank[orca]) {
                    return false;
                }
            }
        }
    }
    return true;
}

int main() {
    int size;
    scanf("%d", &size);

    vector<vector<char>> share(size, vector<char>(size));
    for (auto &row : share) {
        for (char &value : row) {
            int number;
            scanf("%d", &number);
            value = number;
        }
    }
    printf("%s\n", has_two_colours(share) ? "Bazinga!" : "Fail!");
    return 0;
}
