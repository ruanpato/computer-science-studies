// Bipartite matching with augmenting paths, where a size is taken by as many volunteers as it has shirts. A
// volunteer takes a size with a shirt left, or one whose holder can move to the other size that fits them.
// O(m^2) for m volunteers: each search asks each of the six sizes once.
#include <array>
#include <iostream>
#include <map>
#include <string>
#include <vector>

using namespace std;

struct Shirts {
    size_t each; // Shirts of each size
    vector<array<int, 2>> fits;
    vector<vector<int>> holders;
    vector<bool> asked;

    bool place(int volunteer) {
        for (int size : fits[volunteer]) {
            if (asked[size])
                continue;
            asked[size] = true;
            if (holders[size].size() < each) {
                holders[size].push_back(volunteer);
                return true;
            }
            for (int &holder : holders[size]) {
                if (place(holder)) {
                    holder = volunteer;
                    return true;
                }
            }
        }
        return false;
    }
};

int main() {
    const map<string, int> number = {{"XXL", 0}, {"XL", 1}, {"L", 2}, {"M", 3}, {"S", 4}, {"XS", 5}};
    int cases;
    cin >> cases;

    while (cases--) {
        int shirts, volunteers;
        cin >> shirts >> volunteers;
        Shirts all{(size_t)shirts / 6, {}, vector<vector<int>>(6), {}};
        bool everyone = true;
        for (int i = 0; i < volunteers; i++) {
            string one, other;
            cin >> one >> other;
            all.fits.push_back({number.at(one), number.at(other)});
            all.asked.assign(6, false);
            everyone = everyone && all.place(i);
        }
        cout << (everyone ? "YES\n" : "NO\n");
    }
    return 0;
}
