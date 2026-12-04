// Simulation, one day at a time, in hundredths of a foot: F% of the first climb U is U * F hundredths, so
// every height is a whole number and there is no rounding.
// O(d) for d days. The snail stops climbing after at most 100 days and the well has at most 100 feet, so
// the answer comes within a few hundred days.
#include <algorithm>
#include <cstdio>

using namespace std;

int main() {
    int well, climb, slide, fatigue;

    while (scanf("%d %d %d %d", &well, &climb, &slide, &fatigue) == 4 && well != 0) {
        int lost_each_day = climb * fatigue;
        int height = 0, day = 0;
        well *= 100;
        climb *= 100;
        slide *= 100;

        while (true) {
            day++;
            height += climb;
            if (height > well) {
                printf("success on day %d\n", day);
                break;
            }
            height -= slide;
            if (height < 0) {
                printf("failure on day %d\n", day);
                break;
            }
            climb = max(0, climb - lost_each_day);
        }
    }
    return 0;
}
