// Ad hoc: the signs of the differences to the division point give the country; a zero is the border.
// O(1) for each residence.
#include <cstdio>

int main() {
    int residences, division_x, division_y, x, y;

    while (scanf("%d", &residences) == 1 && residences != 0) {
        scanf("%d %d", &division_x, &division_y);
        while (residences--) {
            scanf("%d %d", &x, &y);
            if (x == division_x || y == division_y)
                printf("divisa\n");
            else
                printf("%c%c\n", y > division_y ? 'N' : 'S', x > division_x ? 'E' : 'O');
        }
    }
    return 0;
}
