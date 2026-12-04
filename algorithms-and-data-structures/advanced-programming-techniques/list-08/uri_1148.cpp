// Strongly connected components and Dijkstra's algorithm. Cities that can write to each other are one country
// and exchange letters in no time, so each country becomes one vertex, found with Kosaraju's algorithm, and
// the shortest paths go between countries. Every pair of cities may have an agreement, so both use a matrix,
// and Dijkstra's algorithm looks for the nearest vertex in a vector.
// O(n^2) to read a case with n cities, and O(n^2) for a question.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

const int NEVER = 1000000000;

using Matrix = vector<vector<int>>; // Hours from each vertex to each other, or NEVER

void search(const Matrix &hours, bool backwards, int vertex, vector<int> &country, int mark,
            vector<int> &order) {
    country[vertex] = mark;
    for (int other = 0; other < (int)hours.size(); other++)
        if (country[other] == -1 && (backwards ? hours[other][vertex] : hours[vertex][other]) != NEVER)
            search(hours, backwards, other, country, mark, order);
    order.push_back(vertex);
}

int shortest(const Matrix &hours, int from, int to) {
    const int size = hours.size();
    vector<int> time(size, NEVER);
    vector<bool> done(size, false);
    time[from] = 0;
    while (true) {
        int nearest = -1;
        for (int i = 0; i < size; i++)
            if (!done[i] && time[i] != NEVER && (nearest == -1 || time[i] < time[nearest]))
                nearest = i;
        if (nearest == -1 || nearest == to)
            return time[to];
        done[nearest] = true;
        for (int i = 0; i < size; i++)
            time[i] = min(time[i], time[nearest] + hours[nearest][i]);
    }
}

int main() {
    int cities, agreements;

    while (scanf("%d %d", &cities, &agreements) == 2 && cities != 0) {
        Matrix hours(cities, vector<int>(cities, NEVER));
        while (agreements--) {
            int x, y, h;
            scanf("%d %d %d", &x, &y, &h);
            hours[x - 1][y - 1] = min(hours[x - 1][y - 1], h);
        }

        vector<int> country(cities, -1), order, members;
        for (int city = 0; city < cities; city++)
            if (country[city] == -1)
                search(hours, false, city, country, 0, order);
        country.assign(cities, -1);
        int countries = 0;
        for (int i = cities - 1; i >= 0; i--)
            if (country[order[i]] == -1)
                search(hours, true, order[i], country, countries++, members);

        Matrix between(countries, vector<int>(countries, NEVER));
        for (int x = 0; x < cities; x++)
            for (int y = 0; y < cities; y++)
                between[country[x]][country[y]] = min(between[country[x]][country[y]], hours[x][y]);

        int questions;
        scanf("%d", &questions);
        while (questions--) {
            int from, to;
            scanf("%d %d", &from, &to);
            int time = shortest(between, country[from - 1], country[to - 1]);
            if (time == NEVER)
                printf("Nao e possivel entregar a carta\n");
            else
                printf("%d\n", time);
        }
        printf("\n");
    }
    return 0;
}
