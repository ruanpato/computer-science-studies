// A Fenwick tree in two dimensions: the sum of a rectangle comes from four sums of rectangles that start at
// the corner of the field. The two corners of a question can come in any order.
// O(log x * log y) for a message about a field of x by y, and O(x * y) to clear the tree of each case.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

struct Field {
    int width, height;
    vector<int> tree;

    Field(int width, int height) : width(width), height(height), tree((width + 1) * (height + 1), 0) {}

    void add(int x, int y, int amount) {
        for (int i = x + 1; i <= width; i += i & -i)
            for (int j = y + 1; j <= height; j += j & -j)
                tree[i * (height + 1) + j] += amount;
    }

    int sum(int x, int y) const { // Of the positions from (0, 0) to (x, y), which can be -1
        int total = 0;
        for (int i = x + 1; i > 0; i -= i & -i)
            for (int j = y + 1; j > 0; j -= j & -j)
                total += tree[i * (height + 1) + j];
        return total;
    }
};

int main() {
    int width, height, price;

    while (scanf("%d %d %d", &width, &height, &price) == 3 && (width || height || price)) {
        Field field(width, height);
        int messages;
        scanf("%d", &messages);
        while (messages--) {
            char kind;
            scanf(" %c", &kind);
            if (kind == 'A') {
                int amount, x, y;
                scanf("%d %d %d", &amount, &x, &y);
                field.add(x, y, amount);
            } else {
                int x, y, z, w;
                scanf("%d %d %d %d", &x, &y, &z, &w);
                if (x > z)
                    swap(x, z);
                if (y > w)
                    swap(y, w);
                int total =
                    field.sum(z, w) - field.sum(x - 1, w) - field.sum(z, y - 1) + field.sum(x - 1, y - 1);
                printf("%d\n", total * price);
            }
        }
        printf("\n");
    }
    return 0;
}
