// Greedy: take the jobs by time / fine, smallest first. Swapping two neighbours i and j of an order changes
// only the waits of these two, by T_i * S_j and T_j * S_i, so the order with i first is at least as good when
// T_i * S_j <= T_j * S_i. A stable sort keeps the tied jobs in input order, which is the first in
// lexicographic order.
// O(n log n) for n jobs.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

struct Job {
    int number, days, fine;
};

int main() {
    int cases, size;
    scanf("%d", &cases);

    for (int i = 0; i < cases; i++) {
        scanf("%d", &size);
        vector<Job> jobs(size);
        for (int j = 0; j < size; j++) {
            jobs[j].number = j + 1;
            scanf("%d %d", &jobs[j].days, &jobs[j].fine);
        }

        stable_sort(jobs.begin(), jobs.end(),
                    [](const Job &a, const Job &b) { return a.days * b.fine < b.days * a.fine; });

        if (i > 0)
            printf("\n");
        for (int j = 0; j < size; j++)
            printf("%d%c", jobs[j].number, j + 1 < size ? ' ' : '\n');
    }
    return 0;
}
