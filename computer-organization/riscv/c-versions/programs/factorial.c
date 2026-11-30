/* Reads n and prints n!, computed by the recursive factorial. */
#include <stdio.h>

#include "../io.h"
#include "../recursion.h"

int main(void) {
    printf("Recursive factorial. Type n (0 to 12).\n");
    int32_t n = read_int_between(0, 12);
    printf("%d! = %d\n", (int)n, (int)factorial(n));
    return 0;
}
