/* Reads an array and two positions, swaps the elements at those positions and prints the array before
 * and after. */
#include <stdio.h>

#include "../array.h"
#include "../io.h"

int main(void) {
    int32_t values[32];
    printf("Swap. Type how many values (1 to 32), the values, then two positions from 0, one per line.\n");
    int n = read_int_between(1, 32);
    read_values(values, n);
    int i = read_int_between(0, n - 1);
    int j = read_int_between(0, n - 1);
    printf("before: ");
    print_array(values, n);
    swap(values, i, j);
    printf("after:  ");
    print_array(values, n);
    return 0;
}
