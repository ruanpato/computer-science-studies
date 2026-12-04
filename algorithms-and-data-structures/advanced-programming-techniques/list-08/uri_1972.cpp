// Dijkstra's algorithm on the positions of the maze, with a priority queue: a step costs the energy of the
// beast on the position it goes to, or nothing.
// O(p log p) for p positions.
#include <cstdio>
#include <functional>
#include <queue>
#include <string>
#include <vector>

using namespace std;

const int FAR = 1000000000;

int main() {
    int rows, columns;
    scanf("%d %d", &rows, &columns);

    const int width = columns + 2;
    string maze(width, '#'); // With walls around it
    vector<char> line(columns + 1);
    for (int i = 0; i < rows; i++) {
        scanf("%s", line.data());
        maze += '#' + string(line.data()) + '#';
    }
    maze += string(width, '#');

    int from = maze.find('H'), to = maze.find('E');
    vector<int> energy(maze.size(), FAR);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> open; // Energy and position
    energy[from] = 0;
    open.push({0, from});
    while (!open.empty()) {
        auto [spent, position] = open.top();
        open.pop();
        if (position == to)
            break;
        if (spent > energy[position])
            continue;
        for (int step : {-width, -1, 1, width}) {
            char next = maze[position + step];
            if (next == '#')
                continue;
            int total = spent + (next >= '1' && next <= '9' ? next - '0' : 0);
            if (total < energy[position + step]) {
                energy[position + step] = total;
                open.push({total, position + step});
            }
        }
    }
    if (energy[to] == FAR)
        printf("ARTSKJID\n");
    else
        printf("%d\n", energy[to]);
    return 0;
}
