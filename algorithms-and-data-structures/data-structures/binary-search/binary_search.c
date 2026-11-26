#include <stdio.h>
#include <stdlib.h>
/*Variables dictionary:
        v = vector of values;
        siz = size of vector;
        auxSiz = an auxiliary to insert values into the vector;
        i = auxiliary variable;
        op = option of menu;
        val = value to search position;
        fir = first position;
        mid = middle position;
        las = last postion;
*/

void display(int *v, int siz);
int binary_search(int *v, int val, int fir, int las);
void insert_sorted(int *v, int las);

int main() {
    int *v, siz = 10, op = -1, val, fir = 0, las, pos;
    v = (int *)calloc(siz, sizeof(int)); // Allocate a vector

    for (las = 0; las < siz; las++) {
        printf("Type a value to vector(remains %d)\n", siz - las);
        scanf("%d", v + las);
        insert_sorted(v, las);
    }

    do {
        printf("1) Search the position of a value.\n2) Show all values.\n0) Exit.\n");
        scanf("%d", &op);
        if (op == 1) {
            printf("Type a value to search your position.\n");
            scanf("%d", &val);
            pos = binary_search(v, val, fir, las - 1);
            if (pos == -1)
                printf("The value %d is not in the vector.\n", val);
            else
                printf("The value %d is element %d of the vector.\n", val, pos + 1);
        } else if (op == 2)
            display(v, siz);
        else if (op == 0)
            break;
        else
            printf("Invalid option!!!\n");
    } while (op != 0);

    free(v);
    return 0;
}

void display(int *v, int siz) {
    int i;
    for (i = 0; i < siz; i++) {
        printf("|%d = %d|\n", i + 1, *(v + i));
    }
}

int binary_search(int *v, int val, int fir, int las) {
    int mid = (fir + las) / 2;
    if (fir > las)
        return -1; // Element not found
    if (val < *(v + mid))
        return binary_search(v, val, fir, mid - 1); // The element may be on the left
    else if (val > *(v + mid))
        return binary_search(v, val, mid + 1, las); // The element may be on the right
    else if (val == *(v + mid))
        return mid; // Element found
    else
        return -1; // Element not found
}

void insert_sorted(int *v, int las) {
    int i, j, act;
    las = las + 1;

    for (i = 1; i < las; i++) {
        act = *(v + i);

        for (j = i - 1; (j >= 0) && (act < *(v + j)); j--)
            *(v + j + 1) = *(v + j);

        *(v + j + 1) = act;
    }
}
