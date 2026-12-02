/* Prints the values of a triangle of Stirling numbers, one per line and row by row, by the plain recursion
 * on 32-bit integers.
 *   input: the kind (1 or 2) and the rows, up to 13 or 15, as ../../programs/words.s reads them */
#include <stdio.h>

#include "../../../riscv/c-versions/io.h"
#include "../stirling.h"

int main(void) {
    int32_t kind = read_int_between(FIRST_KIND, SECOND_KIND);
    int32_t rows = read_int_between(1, kind == FIRST_KIND ? 13 : 15);
    for (int32_t n = 1; n <= rows; n++) {
        for (int32_t k = 1; k <= n; k++) {
            printf("%d\n", (int)(kind == FIRST_KIND ? stirling1_word(n, k) : stirling2_word(n, k)));
        }
    }
    return 0;
}
