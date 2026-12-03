#include "numbers.h"

#include <math.h>

// The Taylor series of sine and cosine about 0, for at most 45 degrees: the first term that is missing is
// below 1e-17.
static double series(double radians, int first) {
    double term = first == 1 ? radians : 1, sum = term;
    for (int n = first + 1; n <= first + 15; n += 2) {
        term *= -radians * radians / (n * (n + 1));
        sum += term;
    }
    return sum;
}

double sine(double degrees) {
    double quarters = floor(degrees / 90 + 0.5);
    double radians = (degrees - 90 * quarters) * (PI / 180);
    int quadrant = (int)(quarters - 4 * floor(quarters / 4));
    double value = quadrant % 2 == 0 ? series(radians, 1) : series(radians, 0);
    return quadrant < 2 ? value : -value;
}

double cosine(double degrees) {
    return sine(degrees + 90);
}

double power(double base, int exponent) {
    double result = 1;
    for (; exponent > 0; exponent /= 2) {
        if (exponent % 2 == 1) {
            result *= base;
        }
        base *= base;
    }
    return result;
}

// Newton's method from 1 goes down to the root: far from it each step keeps 4/5 of the distance, and close to
// it each step doubles the digits. Forty steps are enough for the smallest colour of 8 bits.
double fifth_root(double x) {
    if (x <= 0) {
        return 0;
    }
    double root = 1;
    for (int step = 0; step < 40; step++) {
        root = (4 * root + x / power(root, 4)) / 5;
    }
    return root;
}
