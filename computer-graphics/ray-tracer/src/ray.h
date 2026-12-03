// Rays, and where they meet the shapes. A ray is the points origin + t * direction; the direction has any
// length, and t counts in directions.
#ifndef RAY_H
#define RAY_H

#include "vec.h"

typedef struct {
    vec3 origin, direction;
} ray;

static inline vec3 point_on(const ray *way, double t) {
    return add(way->origin, scale(way->direction, t));
}

// Both places where the line of a ray crosses a sphere about the origin, the first one first; they are equal
// when it only touches it. False when it passes beside the sphere.
bool hit_sphere(const ray *way, double radius, double t[2]);

// Where the line of a ray crosses the plane y = 0. False when it is parallel to the plane.
bool hit_plane(const ray *way, double *t);

// Where the line of a ray crosses a triangle, from either side, and the barycentric coordinates there.
// Triangles that share an edge or a corner leave no gap: a ray that goes through it meets one of them, or
// more.
bool hit_triangle(const ray *way, const vec3 corners[3], double *t, vec3 *weights);

// A box with its sides along the axes.
typedef struct {
    vec3 least, most;
} box;

// 1 over each component of a direction, with a very large number where it is 0, for `hit_box`.
vec3 inverse_direction(vec3 direction);

// Where a ray with this origin goes into a box, if it passes through it between the distances t = `least` and
// t = `most`; HUGE_VAL if it does not. A ray along a side can miss it, so the boxes need a little margin.
double hit_box(const box *around, vec3 origin, vec3 inverse, double least, double most);

#endif
