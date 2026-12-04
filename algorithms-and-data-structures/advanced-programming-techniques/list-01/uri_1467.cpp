// Ad hoc: the winner is the player whose value the other two do not share.
// O(1) for a round.
#include <cstdio>

using namespace std;

int main() {
    int a, b, c;

    while (scanf("%d %d %d", &a, &b, &c) == 3) {
        char winner = '*';
        if (a != b && a != c)
            winner = 'A';
        else if (b != a && b != c)
            winner = 'B';
        else if (c != a && c != b)
            winner = 'C';
        printf("%c\n", winner);
    }
    return 0;
}
