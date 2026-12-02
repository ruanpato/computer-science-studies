// Swaps two numbers twice: in a function that receives copies of them, and in one that receives their
// addresses. Only the second one changes the variables of main().
#include "../input.h"

void swap_copies(long a, long b);
void swap_values(long *a, long *b);
void print_drawers(const char *when, long left, long right);

int main(void) {
    long left, right;
    if (!read_number("Socks in the left drawer:", 0, 1000, &left) ||
        !read_number("Socks in the right drawer:", 0, 1000, &right))
        return 1;
    print_drawers("main, at the start", left, right);
    swap_copies(left, right);
    print_drawers("main, after swap_copies", left, right);
    swap_values(&left, &right);
    print_drawers("main, after swap_values", left, right);
    return 0;
}

void swap_copies(long a, long b) {
    long kept = a;
    a = b;
    b = kept;
    print_drawers("swap_copies, at its end", a, b);
}

void swap_values(long *a, long *b) {
    long kept = *a;
    *a = *b;
    *b = kept;
    print_drawers("swap_values, at its end", *a, *b);
}

void print_drawers(const char *when, long left, long right) {
    printf("%-24s %4ld %4ld\n", when, left, right);
}
