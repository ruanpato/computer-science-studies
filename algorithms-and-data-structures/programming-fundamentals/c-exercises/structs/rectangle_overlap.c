// Finds the part that two rectangles share. A rectangle is a record of two points, which are records too.
#include "../input.h"

struct point {
    long x, y;
};

struct rectangle {
    struct point lower_left;
    struct point upper_right;
};

long smaller(long a, long b);
long larger(long a, long b);
bool read_rectangle(const char *prompt, struct rectangle *rectangle);
long area(struct rectangle rectangle);
bool overlap(struct rectangle a, struct rectangle b, struct rectangle *shared);

int main(void) {
    struct rectangle cat, dog, shared;
    if (!read_rectangle("The rug of the cat:", &cat) || !read_rectangle("The rug of the dog:", &dog))
        return 1;
    printf("Areas: %ld and %ld\n", area(cat), area(dog));
    if (overlap(cat, dog, &shared))
        printf("Disputed: from (%ld, %ld) to (%ld, %ld), area %ld\n", shared.lower_left.x,
               shared.lower_left.y, shared.upper_right.x, shared.upper_right.y, area(shared));
    else
        printf("Nothing is disputed: peace in the living room\n");
    return 0;
}

long smaller(long a, long b) {
    return a < b ? a : b;
}

long larger(long a, long b) {
    return a > b ? a : b;
}

bool read_rectangle(const char *prompt, struct rectangle *rectangle) {
    struct point *low = &rectangle->lower_left, *high = &rectangle->upper_right;
    printf("%s\n", prompt);
    return read_number("Left side, as x:", -10000, 9999, &low->x) &&
           read_number("Lower side, as y:", -10000, 9999, &low->y) &&
           read_number("Right side, as x:", low->x + 1, 10000, &high->x) &&
           read_number("Upper side, as y:", low->y + 1, 10000, &high->y);
}

long area(struct rectangle rectangle) {
    return (rectangle.upper_right.x - rectangle.lower_left.x) *
           (rectangle.upper_right.y - rectangle.lower_left.y);
}

// Returns whether they share some area, and only then writes the shared part. Touching sides share none.
bool overlap(struct rectangle a, struct rectangle b, struct rectangle *shared) {
    struct rectangle common = {
        {larger(a.lower_left.x, b.lower_left.x), larger(a.lower_left.y, b.lower_left.y)},
        {smaller(a.upper_right.x, b.upper_right.x), smaller(a.upper_right.y, b.upper_right.y)},
    };
    if (common.lower_left.x >= common.upper_right.x || common.lower_left.y >= common.upper_right.y)
        return false;
    *shared = common;
    return true;
}
