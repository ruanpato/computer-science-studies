// The few functions that the pictures need and that a library may round its own way. They are built from the
// four operations, which IEEE 754 defines to the last bit, so that a picture has the same bytes on every
// machine.
#ifndef NUMBERS_H
#define NUMBERS_H

#define PI 3.14159265358979323846

// The sine and the cosine of an angle in degrees, exact at the multiples of 90.
double sine(double degrees);
double cosine(double degrees);

// base^exponent, by squaring.
double power(double base, int exponent);

// The number r with r^5 = x, for x from 0 to 1.
double fifth_root(double x);

// The value, or the limit that it goes past.
static inline double clamp(double value, double least, double most) {
    return value < least ? least : value > most ? most : value;
}

#endif
