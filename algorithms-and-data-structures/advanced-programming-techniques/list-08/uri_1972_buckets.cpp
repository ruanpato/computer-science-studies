// Dijkstra's algorithm with buckets in place of the priority queue of uri_1972.cpp (Dial's algorithm). A step
// costs at most 9, so the open positions always have one of ten energies in a row, and the bucket of each one
// is its energy modulo 10.
// O(p + e) for p positions and an answer of e, at most 9 p.
#include <array>
#include <cstdio>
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
    array<vector<int>, 10> buckets;
    energy[from] = 0;
    buckets[0].push_back(from);
    for (int spent = 0, empty = 0; empty < 10 && energy[to] >= spent; spent++) {
        vector<int> &bucket = buckets[spent % 10];
        empty = bucket.empty() ? empty + 1 : 0;
        while (!bucket.empty()) { // A step without a beast goes back into this bucket
            int position = bucket.back();
            bucket.pop_back();
            if (energy[position] < spent)
                continue;
            for (int step : {-width, -1, 1, width}) {
                char next = maze[position + step];
                if (next == '#')
                    continue;
                int total = spent + (next >= '1' && next <= '9' ? next - '0' : 0);
                if (total < energy[position + step]) {
                    energy[position + step] = total;
                    buckets[total % 10].push_back(position + step);
                }
            }
        }
    }
    if (energy[to] == FAR)
        printf("ARTSKJID\n");
    else
        printf("%d\n", energy[to]);
    return 0;
}
