/* Reads an array, sorts it by selection and prints it before and after. */
#include <stdio.h>

#include "../array.h"
#include "../io.h"

int main(void) {
    int32_t values[32];
    printf("Selection sort. Type how many values (0 to 32), then the values, one per line.\n");
    int n = read_int_between(0, 32);
    read_values(values, n);
    printf("before: ");
    print_array(values, n);
    selection_sort(values, n);
    printf("after:  ");
    print_array(values, n);
    return 0;
}
