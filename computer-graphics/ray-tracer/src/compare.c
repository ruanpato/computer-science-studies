#include "compare.h"

#include <stdlib.h>

static int distance(const double steps[256], double a, double b) {
    return abs(srgb_level(steps, a) - srgb_level(steps, b));
}

image_difference compare_images(const image *one, const image *other) {
    double steps[256];
    srgb_steps(steps);
    image_difference sum = {0, 0};
    for (int i = 0; i < one->width * one->height; i++) {
        vec3 a = one->pixels[i], b = other->pixels[i];
        int red = distance(steps, a.x, b.x), green = distance(steps, a.y, b.y),
            blue = distance(steps, a.z, b.z);
        int most = red > green ? red : green;
        most = most > blue ? most : blue;
        sum.pixels += most > 1;
        sum.levels = most > sum.levels ? most : sum.levels;
    }
    return sum;
}
