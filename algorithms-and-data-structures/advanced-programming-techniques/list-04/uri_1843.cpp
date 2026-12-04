// Breadth-first search over the states of the game. After a click the cells around the corner that have one
// colour form a region, and every other cell still has its first colour, so a state is the set of cells of
// the region, in 20 bits, and its colour.
// O(s * c * n) for s states, c colours and n cells, with at most 10 * 2^20 states; the search meets far
// fewer.
#include <cstdio>
#include <queue>
#include <vector>

using namespace std;

int rows, columns;
vector<int> colours; // Of each cell, before any click

// The region after a click on the new colour: whatever the corner reaches through cells of the two colours.
int click(int region, int colour, int new_colour) {
    int reached = 0;
    vector<int> stack = {0};
    while (!stack.empty()) {
        int cell = stack.back();
        stack.pop_back();
        if (reached >> cell & 1)
            continue;
        if (!(region >> cell & 1) && colours[cell] != colour && colours[cell] != new_colour)
            continue;
        reached |= 1 << cell;
        if (cell >= columns)
            stack.push_back(cell - columns);
        if (cell + columns < rows * columns)
            stack.push_back(cell + columns);
        if (cell % columns > 0)
            stack.push_back(cell - 1);
        if (cell % columns < columns - 1)
            stack.push_back(cell + 1);
    }
    return reached;
}

// Whether a cell outside the region has the colour, since a click takes the colour of a cell.
bool is_outside(int region, int colour) {
    for (int cell = 0; cell < rows * columns; cell++)
        if (!(region >> cell & 1) && colours[cell] == colour)
            return true;
    return false;
}

int main() {
    scanf("%d %d", &rows, &columns);
    colours.resize(rows * columns);
    for (int &colour : colours)
        scanf("%1d", &colour);

    const int everything = (1 << (rows * columns)) - 1;
    vector<char> seen(10 << (rows * columns), false);
    queue<pair<int, int>> states; // Region and colour
    int clicks = 0;

    int start = click(0, colours[0], colours[0]);
    states.push({start, colours[0]});
    seen[start * 10 + colours[0]] = true;
    while (true) {
        for (size_t left = states.size(); left > 0; left--) {
            auto [region, colour] = states.front();
            states.pop();
            if (region == everything) {
                printf("%d\n", clicks);
                return 0;
            }
            for (int new_colour = 0; new_colour < 10; new_colour++) {
                if (new_colour == colour || !is_outside(region, new_colour))
                    continue;
                int next = click(region, colour, new_colour);
                if (!seen[next * 10 + new_colour]) {
                    seen[next * 10 + new_colour] = true;
                    states.push({next, new_colour});
                }
            }
        }
        clicks++;
    }
}
