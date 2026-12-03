// Vectors of three and four numbers, and 4x4 matrices. A matrix multiplies a column vector that stands on its
// right, so in A * B the transform B happens first. y points up and the camera looks along -z.
#ifndef VEC_H
#define VEC_H

#include <math.h>
#include <stdbool.h>

typedef struct {
    double x, y, z;
} vec3;

typedef struct {
    double x, y, z, w;
} vec4;

typedef struct {
    double at[4][4]; // row, column
} mat4;

static inline vec3 add(vec3 a, vec3 b) {
    return (vec3){a.x + b.x, a.y + b.y, a.z + b.z};
}

static inline vec3 subtract(vec3 a, vec3 b) {
    return (vec3){a.x - b.x, a.y - b.y, a.z - b.z};
}

static inline vec3 scale(vec3 a, double factor) {
    return (vec3){a.x * factor, a.y * factor, a.z * factor};
}

// Component by component, for colours.
static inline vec3 multiply(vec3 a, vec3 b) {
    return (vec3){a.x * b.x, a.y * b.y, a.z * b.z};
}

static inline double dot(vec3 a, vec3 b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

static inline vec3 cross(vec3 a, vec3 b) {
    return (vec3){a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}

static inline double length(vec3 a) {
    return sqrt(dot(a, a));
}

// A vector of length 1 in the same direction; the zero vector stays as it is.
static inline vec3 normalize(vec3 a) {
    double size = length(a);
    return size > 0 ? scale(a, 1 / size) : a;
}

// The mirror image of the direction `a`, which leaves a surface, about the unit normal `n`.
static inline vec3 reflect(vec3 a, vec3 n) {
    return subtract(scale(n, 2 * dot(a, n)), a);
}

mat4 identity(void);
mat4 matrix_product(const mat4 *a, const mat4 *b);
mat4 translation(vec3 by);
mat4 scaling(vec3 by);

// Rx * Ry * Rz, in degrees: what is turned goes about its z axis first, and then about y and x.
mat4 rotation(vec3 degrees);

// From the world to the frame of a camera at `eye` that looks at `target`, which becomes a point of -z.
mat4 look_at(vec3 eye, vec3 target, vec3 up);

// From the frame of the camera to clip space. After the division by w, what is between the planes at the
// distances `near` and `far` and inside the vertical angle `degrees` is in the cube from -1 to 1.
mat4 perspective(double degrees, double aspect, double near, double far);

vec4 transform(const mat4 *m, vec4 v);

// A point has w = 1 and is moved by a translation; a direction has w = 0 and is not.
vec3 transform_point(const mat4 *m, vec3 point);
vec3 transform_direction(const mat4 *m, vec3 direction);

// The inverse of a matrix whose last row is 0 0 0 1. False when it has none.
bool invert_affine(const mat4 *m, mat4 *inverse);

// A normal goes through the transpose of the inverse: see the concept note. The result has any length.
vec3 transform_normal(const mat4 *inverse, vec3 normal);

#endif
