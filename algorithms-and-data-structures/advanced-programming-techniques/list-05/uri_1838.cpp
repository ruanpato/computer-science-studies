// Dynamic programming over the minutes of the week: the longest time in use up to a minute is the one up to
// the minute before, or a request that ends now added to the longest time up to its start.
// O(n + t) for n requests in t minutes.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

const int WEEK = 3600;

int main() {
    int requests;
    scanf("%d", &requests);

    vector<vector<int>> starts(WEEK + 1); // Of the requests that end at each minute
    while (requests--) {
        int from, to;
        scanf("%d %d", &from, &to);
        starts[to].push_back(from);
    }
    vector<int> used(WEEK + 1, 0);
    for (int minute = 1; minute <= WEEK; minute++) {
        used[minute] = used[minute - 1];
        for (int from : starts[minute])
            used[minute] = max(used[minute], used[from] + minute - from);
    }
    printf("%d\n", used[WEEK]);
    return 0;
}
