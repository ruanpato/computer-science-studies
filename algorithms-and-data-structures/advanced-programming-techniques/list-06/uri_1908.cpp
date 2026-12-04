// Breadth-first search in a graph with two kinds of vertices, campi and lines: a ticket goes from a campus
// to every campus of one of its lines, so each line is opened once.
// O(n + s) for n campi and s stops in all the lines.
#include <cstdio>
#include <queue>
#include <vector>

using namespace std;

int main() {
    int campi, lines;
    scanf("%d %d", &campi, &lines);

    vector<vector<int>> stops(lines), lines_of(campi + 1);
    for (int line = 0; line < lines; line++) {
        int size;
        scanf("%d", &size);
        stops[line].resize(size);
        for (int &campus : stops[line]) {
            scanf("%d", &campus);
            lines_of[campus].push_back(line);
        }
    }

    vector<int> tickets(campi + 1, -1);
    vector<bool> opened(lines, false);
    queue<int> next;
    tickets[1] = 0;
    next.push(1);
    while (!next.empty()) {
        int campus = next.front();
        next.pop();
        for (int line : lines_of[campus]) {
            if (opened[line])
                continue;
            opened[line] = true;
            for (int other : stops[line]) {
                if (tickets[other] == -1) {
                    tickets[other] = tickets[campus] + 1;
                    next.push(other);
                }
            }
        }
    }
    printf("%d\n", tickets[campi]);
    return 0;
}
