/* Reads an array and prints its smallest value and the index where that value first appears. */
#include <stdio.h>

#include "../array.h"
#include "../io.h"

int main(void) {
    int32_t values[32];
    printf("Minimum of an array. Type how many values (1 to 32), then the values, one per line.\n");
    int n = read_int_between(1, 32);
    read_values(values, n);
    printf("array:   ");
    print_array(values, n);
    int32_t minimum;
    int index = min_index(values, n, &minimum);
    printf("minimum: %d, first found at index %d\n", (int)minimum, index);
    return 0;
}
