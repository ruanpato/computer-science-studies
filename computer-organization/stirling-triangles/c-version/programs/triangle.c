/* Prints a triangle of Stirling numbers, computed by one of three methods.
 *   input: the kind (1 or 2), the method (1 to 3) and the rows, as ../../programs/triangle.s reads them */
#include <stdio.h>

#include "../../../riscv/c-versions/io.h"
#include "../output.h"
#include "../stirling.h"

int main(void) {
    static const char *const methods[] = {"", "recursive", "memoised", "iterative"};
    printf("Kind: 1 (first) or 2 (second)\n");
    int32_t kind = read_int_between(FIRST_KIND, SECOND_KIND);
    printf("Method: 1 (recursive), 2 (memoised) or 3 (iterative)\n");
    int32_t method = read_int_between(RECURSIVE, ITERATIVE);
    int32_t largest = method == RECURSIVE  ? RECURSIVE_ROWS
                      : kind == FIRST_KIND ? FIRST_KIND_ROWS
                                           : SECOND_KIND_ROWS;
    printf("Rows: 1 to %d\n", (int)largest);
    int32_t rows = read_int_between(1, largest);

    fill_triangle(kind, method, rows);
    printf("\nStirling numbers of the %s kind, %s: row n holds k = 1 to n\n",
           kind == FIRST_KIND ? "first" : "second", methods[method]);
    print_triangle(rows);
    printf("Recursive calls: %u\n", (unsigned)stirling_calls);
    return 0;
}
