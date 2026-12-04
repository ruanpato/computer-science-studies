// Dynamic programming from the last year to the first: the lowest cost from a year on depends only on the age
// of the still at its start, which is kept, or sold for a new one. Going forward again, the still is replaced
// whenever that costs no more than keeping it, so the replacements come as early as they can.
// O(n * m) for n years and stills that last m years.
#include <algorithm>
#include <cstdio>
#include <limits>
#include <vector>

using namespace std;

int main() {
    int years, first_age, max_age, price;

    while (scanf("%d %d %d %d", &years, &first_age, &max_age, &price) == 4) {
        vector<int> upkeep(max_age), value(max_age + 1, 0);
        for (int &cost : upkeep)
            scanf("%d", &cost);
        for (int age = 1; age <= max_age; age++)
            scanf("%d", &value[age]);

        // cost[y][a]: from year y to the last one, with a still of age a at the start of year y
        vector<vector<int>> cost(years + 2, vector<int>(max_age + 1, 0));
        auto keep = [&](int year, int age) {
            return age == max_age ? numeric_limits<int>::max() : upkeep[age] + cost[year + 1][age + 1];
        };
        auto replace = [&](int year, int age) { return price - value[age] + upkeep[0] + cost[year + 1][1]; };
        for (int year = years; year >= 1; year--)
            for (int age = 1; age <= max_age; age++)
                cost[year][age] = min(keep(year, age), replace(year, age));

        printf("%d\n", cost[1][first_age]);
        int age = first_age;
        bool replaced = false;
        for (int year = 1; year <= years; year++) {
            if (replace(year, age) <= keep(year, age)) {
                printf("%s%d", replaced ? " " : "", year);
                replaced = true;
                age = 0;
            }
            age++;
        }
        printf("%s\n", replaced ? "" : "0");
    }
    return 0;
}
