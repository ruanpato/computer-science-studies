// Simulation: every light repeats its colours after twice its cycle time, so the program walks the seconds
// from the first change to orange up to five hours and asks each light for its colour.
// O(s * n) for s seconds and n lights, at most 18 000 * 100 steps for each scenario.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

const int FIVE_HOURS = 5 * 60 * 60;

bool is_green(int cycle, int second) {
    return second % (2 * cycle) < cycle - 5; // The last 5 seconds of the green are orange
}

int first_second_all_green(const vector<int> &cycles) { // -1 when it takes more than five hours
    int first_orange = *min_element(cycles.begin(), cycles.end()) - 5;
    for (int second = first_orange; second <= FIVE_HOURS; second++) {
        if (all_of(cycles.begin(), cycles.end(), [&](int cycle) { return is_green(cycle, second); }))
            return second;
    }
    return -1;
}

int main() {
    vector<int> cycles;
    int cycle;

    while (scanf("%d", &cycle) == 1) {
        if (cycle != 0) {
            cycles.push_back(cycle);
            continue;
        }
        if (cycles.empty()) // A scenario without lights ends the input
            break;

        int second = first_second_all_green(cycles);
        if (second == -1)
            printf("Signals fail to synchronise in 5 hours\n");
        else
            printf("%02d:%02d:%02d\n", second / 3600, second / 60 % 60, second % 60);
        cycles.clear();
    }
    return 0;
}
