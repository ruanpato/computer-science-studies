// A segment tree: a node keeps how many players of its interval use each symbol, and how many changes the
// whole interval went through that its children do not know of. A change turns the three counts.
// O(log n) for an operation on n players.
#include <array>
#include <cstdio>
#include <vector>

using namespace std;

using Counts = array<int, 3>; // Man, elephant and mouse

struct Node {
    Counts counts;
    int changes; // Of the whole interval, from 0 to 2, still to be passed to the children
};

struct Queue {
    vector<Node> tree;

    explicit Queue(int size) : tree(4 * size) {
        build(1, 1, size);
    }

    void build(int node, int from, int to) {
        tree[node] = {{to - from + 1, 0, 0}, 0}; // Everyone starts with the man
        if (from == to)
            return;
        int middle = (from + to) / 2;
        build(2 * node, from, middle);
        build(2 * node + 1, middle + 1, to);
    }

    void turn(int node, int times) {
        Counts old = tree[node].counts;
        for (int symbol = 0; symbol < 3; symbol++)
            tree[node].counts[(symbol + times) % 3] = old[symbol];
        tree[node].changes = (tree[node].changes + times) % 3;
    }

    void push(int node) {
        if (tree[node].changes == 0)
            return;
        turn(2 * node, tree[node].changes);
        turn(2 * node + 1, tree[node].changes);
        tree[node].changes = 0;
    }

    void change(int node, int from, int to, int a, int b) {
        if (a <= from && to <= b) {
            turn(node, 1);
            return;
        }
        push(node);
        int middle = (from + to) / 2;
        if (a <= middle)
            change(2 * node, from, middle, a, b);
        if (b > middle)
            change(2 * node + 1, middle + 1, to, a, b);
        for (int symbol = 0; symbol < 3; symbol++)
            tree[node].counts[symbol] = tree[2 * node].counts[symbol] + tree[2 * node + 1].counts[symbol];
    }

    void count(int node, int from, int to, int a, int b, Counts &total) {
        if (a <= from && to <= b) {
            for (int symbol = 0; symbol < 3; symbol++)
                total[symbol] += tree[node].counts[symbol];
            return;
        }
        push(node);
        int middle = (from + to) / 2;
        if (a <= middle)
            count(2 * node, from, middle, a, b, total);
        if (b > middle)
            count(2 * node + 1, middle + 1, to, a, b, total);
    }
};

int main() {
    int size, operations;

    while (scanf("%d %d", &size, &operations) == 2) {
        Queue queue(size);
        while (operations--) {
            char kind;
            int a, b;
            scanf(" %c %d %d", &kind, &a, &b);
            if (kind == 'M') {
                queue.change(1, 1, size, a, b);
            } else {
                Counts total = {0, 0, 0};
                queue.count(1, 1, size, a, b, total);
                printf("%d %d %d\n", total[0], total[1], total[2]);
            }
        }
        printf("\n");
    }
    return 0;
}
