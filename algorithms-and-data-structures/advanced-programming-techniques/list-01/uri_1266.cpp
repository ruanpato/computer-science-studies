// Ad hoc: a gap of g posts in a row takes a wooden post at every second position, floor(g / 2) of them. The
// fence is a circle, so the walk starts after a post that stands; with none, ceil(n / 2) posts close it.
// O(n) for n posts.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

int main() {
    int size;

    while (scanf("%d", &size) == 1 && size != 0) {
        vector<int> stands(size);
        for (int &post : stands)
            scanf("%d", &post);

        int first = find(stands.begin(), stands.end(), 1) - stands.begin();
        if (first == size) {
            printf("%d\n", (size + 1) / 2);
            continue;
        }
        int wooden = 0, gap = 0;
        for (int i = 1; i <= size; i++) { // Ends at the post where it started
            if (stands[(first + i) % size]) {
                wooden += gap / 2;
                gap = 0;
            } else {
                gap++;
            }
        }
        printf("%d\n", wooden);
    }
    return 0;
}
