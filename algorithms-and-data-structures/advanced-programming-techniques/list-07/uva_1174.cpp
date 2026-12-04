// Minimum spanning tree with Kruskal's algorithm: the links from the cheapest to the dearest, each one taken
// when it joins two groups of cities. A map gives a number to each name.
// O(n log n) for n links.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_map>
#include <vector>

using namespace std;

struct Link {
    int a, b, cost;
};

int find_root(vector<int> &parent, int city) {
    while (parent[city] != city)
        city = parent[city] = parent[parent[city]];
    return city;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int cases, cities, size;
    cin >> cases;

    for (int i = 0; i < cases; i++) {
        cin >> cities >> size;
        unordered_map<string, int> number;
        auto number_of = [&](const string &name) {
            return number.emplace(name, number.size()).first->second;
        };

        vector<Link> links(size);
        string from, to;
        for (Link &link : links) {
            cin >> from >> to >> link.cost;
            link.a = number_of(from);
            link.b = number_of(to);
        }
        sort(links.begin(), links.end(), [](const Link &x, const Link &y) { return x.cost < y.cost; });

        vector<int> parent(number.size());
        iota(parent.begin(), parent.end(), 0);
        int total = 0;
        for (const Link &link : links) {
            int a = find_root(parent, link.a), b = find_root(parent, link.b);
            if (a != b) {
                parent[a] = b;
                total += link.cost;
            }
        }

        if (i > 0)
            cout << '\n';
        cout << total << '\n';
    }
    return 0;
}
