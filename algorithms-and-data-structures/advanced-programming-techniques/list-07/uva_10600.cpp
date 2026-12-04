// Second best spanning tree: Kruskal's algorithm finds the cheapest tree, and the second one leaves out some
// link of the first, so Kruskal runs again without each link of the first tree and the cheapest of those
// trees is the second.
// O(m log m + n * m) for n schools and m connections; the links are sorted once.
#include <algorithm>
#include <cstdio>
#include <numeric>
#include <vector>

using namespace std;

struct Link {
    int a, b, cost;
};

int find_root(vector<int> &parent, int school) {
    while (parent[school] != school)
        school = parent[school] = parent[parent[school]];
    return school;
}

// The links of the cheapest tree without the link `banned`; fewer than schools - 1 when there is no tree
vector<int> cheapest_tree(const vector<Link> &links, int schools, int banned) {
    vector<int> parent(schools), taken;
    iota(parent.begin(), parent.end(), 0);
    for (int i = 0; i < (int)links.size() && (int)taken.size() < schools - 1; i++) {
        int a = find_root(parent, links[i].a), b = find_root(parent, links[i].b);
        if (i != banned && a != b) {
            parent[a] = b;
            taken.push_back(i);
        }
    }
    return taken;
}

int cost_of(const vector<Link> &links, const vector<int> &tree) {
    int total = 0;
    for (int link : tree)
        total += links[link].cost;
    return total;
}

int main() {
    int cases, schools, size;
    scanf("%d", &cases);

    while (cases--) {
        scanf("%d %d", &schools, &size);
        vector<Link> links(size);
        for (Link &link : links) {
            scanf("%d %d %d", &link.a, &link.b, &link.cost);
            link.a--;
            link.b--;
        }
        sort(links.begin(), links.end(), [](const Link &x, const Link &y) { return x.cost < y.cost; });

        vector<int> first = cheapest_tree(links, schools, -1);
        int second_cost = -1;
        for (int banned : first) {
            vector<int> other = cheapest_tree(links, schools, banned);
            if ((int)other.size() < schools - 1)
                continue;
            int cost = cost_of(links, other);
            if (second_cost == -1 || cost < second_cost)
                second_cost = cost;
        }
        printf("%d %d\n", cost_of(links, first), second_cost);
    }
    return 0;
}
