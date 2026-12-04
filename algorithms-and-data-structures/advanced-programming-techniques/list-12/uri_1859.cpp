// Minimum cut of a graph with Stoer and Wagner's algorithm. Two people are relatives when their circular
// codes share a piece with at least P% of the length, and it is enough to look at the pieces with exactly the
// smallest length allowed. Each piece becomes a pair of hashes that roll along the code; equal pairs, once
// sorted, show who shares a piece. Two different pieces could have the same pair, with a chance of about
// 10^-7 for 5 * 10^5 pieces if the hashes spread like random numbers. O(n l log(n l) + n^3) for n people with
// codes of l letters.
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

struct Piece {
    long long first, second;
    int owner;

    bool operator<(const Piece &other) const {
        if (first != other.first)
            return first < other.first;
        return second != other.second ? second < other.second : owner < other.owner;
    }
};

// The hash of each circular piece of the code, by where it starts
vector<long long> roll(const string &code, size_t piece, long long base, long long prime) {
    if (piece == 0)
        return vector<long long>(code.size(), 0); // Everyone shares the empty piece
    long long top = 1, hash = 0;                  // top: the weight of the letter that leaves
    for (size_t i = 0; i < piece; i++) {
        hash = (hash * base + code[i]) % prime;
        top = i == 0 ? 1 : top * base % prime;
    }
    vector<long long> hashes;
    for (size_t start = 0; start < code.size(); start++) {
        hashes.push_back(hash);
        hash = (hash + prime - code[start] * top % prime) % prime;
        hash = (hash * base + code[(start + piece) % code.size()]) % prime;
    }
    return hashes;
}

int minimum_cut(vector<vector<int>> weight) {
    vector<int> alive(weight.size());
    for (size_t i = 0; i < alive.size(); i++)
        alive[i] = i;

    int best = weight.size() * weight.size();
    while (alive.size() > 1) {
        // Each step takes the group most tied to the ones already taken; the last one gives a cut
        vector<int> tie(weight.size(), 0), order, left = alive;
        while (!left.empty()) {
            auto next = max_element(left.begin(), left.end(), [&](int a, int b) { return tie[a] < tie[b]; });
            order.push_back(*next);
            left.erase(next);
            for (int other : left)
                tie[other] += weight[order.back()][other];
        }
        int last = order.back(), before = order[order.size() - 2];
        best = min(best, tie[last]);
        for (int other : alive) {
            weight[before][other] += weight[last][other];
            weight[other][before] = weight[before][other];
        }
        alive.erase(find(alive.begin(), alive.end(), last));
    }
    return best;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int size, percent;

    while (cin >> size >> percent) {
        vector<Piece> pieces;
        for (int person = 0; person < size; person++) {
            string code;
            cin >> code;
            const size_t piece = (code.size() * percent + 99) / 100;
            const auto first = roll(code, piece, 131, 1000000007), second = roll(code, piece, 137, 998244353);
            for (size_t i = 0; i < code.size(); i++)
                pieces.push_back({first[i], second[i], person});
        }
        sort(pieces.begin(), pieces.end());

        vector<vector<int>> relatives(size, vector<int>(size, 0));
        for (size_t i = 0, end; i < pieces.size(); i = end) {
            vector<int> owners;
            for (end = i; end < pieces.size() && pieces[end].first == pieces[i].first &&
                          pieces[end].second == pieces[i].second;
                 end++)
                if (owners.empty() || owners.back() != pieces[end].owner)
                    owners.push_back(pieces[end].owner);
            for (int a : owners)
                for (int b : owners)
                    relatives[a][b] = a != b;
        }
        cout << minimum_cut(relatives) << '\n';
    }
    return 0;
}
