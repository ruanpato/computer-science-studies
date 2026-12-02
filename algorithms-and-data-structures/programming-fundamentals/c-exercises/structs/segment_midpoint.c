// Declares a point as a record of two coordinates. The functions receive points by value, and midpoint()
// returns one.
#include "../input.h"
#include <math.h>

struct point {
    double x, y;
};

bool read_point(const char *prompt, struct point *point);
struct point midpoint(struct point a, struct point b);
double distance(struct point a, struct point b);

int main(void) {
    struct point sofa, fridge;
    if (!read_point("Where is the sofa, as x y?", &sofa) ||
        !read_point("Where is the fridge, as x y?", &fridge))
        return 1;
    struct point halfway = midpoint(sofa, fridge);
    printf("Distance: %.2f\n", distance(sofa, fridge));
    printf("Put the snack table at (%.2f, %.2f), %.2f from both\n", halfway.x, halfway.y,
           distance(sofa, halfway));
    return 0;
}

bool read_point(const char *prompt, struct point *point) {
    printf("%s\n", prompt);
    if (scanf("%lf %lf", &point->x, &point->y) != 2 || !isfinite(point->x) || !isfinite(point->y)) {
        fprintf(stderr, "Type two numbers, such as 1.5 -2\n");
        return false;
    }
    return true;
}

struct point midpoint(struct point a, struct point b) {
    struct point middle = {(a.x + b.x) / 2, (a.y + b.y) / 2};
    return middle;
}

double distance(struct point a, struct point b) {
    return sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y));
}
