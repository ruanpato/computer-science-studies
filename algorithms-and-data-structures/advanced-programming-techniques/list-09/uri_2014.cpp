// Bipartite matching with augmenting paths: each antigen of the group asked has to come from a different
// parent that has it. The other parents are no obstacle: one without some antigen can give the allele with
// none, and one with all of them can give an antigen that is already there. Only the empty group needs every
// parent to give the allele with none.
// O(q n^3) for n parents and q groups.
#include <cstdio>
#include <vector>

using namespace std;

struct Family {
    int size;
    vector<vector<bool>> has; // has[parent][antigen]
    vector<int> given;        // The antigen each parent gives, or -1
    vector<bool> asked;

    bool find_parent(int antigen) {
        for (int parent = 0; parent < size; parent++) {
            if (!has[parent][antigen] || asked[parent])
                continue;
            asked[parent] = true;
            if (given[parent] == -1 || find_parent(given[parent])) {
                given[parent] = antigen;
                return true;
            }
        }
        return false;
    }
};

vector<int> read_group() {
    int size;
    scanf("%d", &size);
    vector<int> group(size);
    for (int &antigen : group) {
        scanf("%d", &antigen);
        antigen--;
    }
    return group;
}

int main() {
    int size, questions;

    while (scanf("%d %d", &size, &questions) == 2) {
        Family family{size, vector<vector<bool>>(size, vector<bool>(size, false)), {}, {}};
        bool someone_has_all = false;
        for (int parent = 0; parent < size; parent++) {
            vector<int> group = read_group();
            for (int antigen : group)
                family.has[parent][antigen] = true;
            someone_has_all = someone_has_all || (int)group.size() == size;
        }
        while (questions--) {
            vector<int> group = read_group();
            bool possible = !group.empty() || !someone_has_all;
            family.given.assign(size, -1);
            for (int antigen : group) {
                family.asked.assign(size, false);
                possible = possible && family.find_parent(antigen);
            }
            puts(possible ? "Y" : "N");
        }
    }
    return 0;
}
