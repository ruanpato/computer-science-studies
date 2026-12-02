// Puts three numbers in ascending order with a function that orders two, called three times. The function
// receives addresses and passes the ones it got to the function that swaps.
#include "../input.h"

void swap(long *a, long *b);
bool order_two(long *smaller, long *larger);
int order_three(long *first, long *second, long *third);

int main(void) {
    long first, second, third;
    if (!read_number("Height of the first garden gnome, in cm:", 1, 300, &first) ||
        !read_number("Height of the second garden gnome, in cm:", 1, 300, &second) ||
        !read_number("Height of the third garden gnome, in cm:", 1, 300, &third))
        return 1;
    int swaps = order_three(&first, &second, &third);
    printf("For the photo, from left to right: %ld %ld %ld\n", first, second, third);
    printf("Swaps: %d\n", swaps);
    return 0;
}

void swap(long *a, long *b) {
    long kept = *a;
    *a = *b;
    *b = kept;
}

// Returns whether it had to swap them.
bool order_two(long *smaller, long *larger) {
    if (*smaller <= *larger)
        return false;
    swap(smaller, larger);
    return true;
}

// Returns how many swaps it took.
int order_three(long *first, long *second, long *third) {
    int swaps = 0;
    swaps += order_two(first, second);
    swaps += order_two(second, third);
    swaps += order_two(first, second);
    return swaps;
}
