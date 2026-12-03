#include "ray.h"

// With |o + t d|^2 = r^2 and b = -o.d, the crossings are t = (b -+ sqrt(a (r^2 - h^2))) / a, where h is the
// distance from the middle to the line. Taking h from the nearest point of the line, and one of the two
// crossings from their product, keeps the digits that b^2 - a c loses when the sphere is far away and small.
bool hit_sphere(const ray *way, double radius, double t[2]) {
    double a = dot(way->direction, way->direction), b = -dot(way->origin, way->direction);
    vec3 nearest = point_on(way, b / a);
    double inside = radius * radius - dot(nearest, nearest);
    if (!(inside >= 0)) {
        return false;
    }
    double root = sqrt(a * inside), q = b >= 0 ? b + root : b - root;
    double c = dot(way->origin, way->origin) - radius * radius;
    double one = q / a, other = q != 0 ? c / q : one;
    t[0] = one < other ? one : other;
    t[1] = one < other ? other : one;
    return true;
}

bool hit_plane(const ray *way, double *t) {
    if (way->direction.y == 0) {
        return false;
    }
    *t = -way->origin.y / way->direction.y;
    return true;
}

typedef struct {
    double x, y;
} point2;

// Where a corner is for who looks along the ray, up to a factor: two of the components of corner x direction,
// the ones about the axes across the one where the ray goes furthest.
static point2 seen_along(vec3 corner, vec3 direction) {
    vec3 away = {fabs(direction.x), fabs(direction.y), fabs(direction.z)}, turned = cross(corner, direction);
    return away.z >= away.x && away.z >= away.y ? (point2){turned.x, turned.y}
           : away.y >= away.x                   ? (point2){turned.z, turned.x}
                                                : (point2){turned.y, turned.z};
}

// Twice the area of the triangle of two corners and the ray, which is at (0, 0): the edge function of the
// rasteriser. Rounding keeps the order of the two products, so a sign that is not 0 is always the right one.
static double edge_about_ray(point2 a, point2 b) {
    return a.x * b.y - a.y * b.x;
}

// Every triangle puts a corner that they share at the same point, and the signs are right there, so the ray
// is in one of the triangles around a corner as surely as a point is in one of the pieces of a map. This is
// the idea of Woop, Benthin and Wald.
bool hit_triangle(const ray *way, const vec3 corners[3], double *t, vec3 *weights) {
    vec3 a = subtract(corners[0], way->origin), b = subtract(corners[1], way->origin),
         c = subtract(corners[2], way->origin);
    point2 at_a = seen_along(a, way->direction), at_b = seen_along(b, way->direction),
           at_c = seen_along(c, way->direction);
    double of_a = edge_about_ray(at_b, at_c), of_b = edge_about_ray(at_c, at_a),
           of_c = edge_about_ray(at_a, at_b);
    if ((of_a < 0 || of_b < 0 || of_c < 0) && (of_a > 0 || of_b > 0 || of_c > 0)) {
        return false;
    }
    double sum = of_a + of_b + of_c;
    if (sum == 0) {
        return false; // the ray is in the plane of the triangle, or the triangle has no area
    }
    *weights = (vec3){of_a / sum, of_b / sum, of_c / sum};
    vec3 at = add(add(scale(a, weights->x), scale(b, weights->y)), scale(c, weights->z));
    *t = dot(at, way->direction) / dot(way->direction, way->direction);
    return true;
}

static double inverse_or_large(double value) {
    return fabs(value) > 1e-290 ? 1 / value : 1e290;
}

vec3 inverse_direction(vec3 direction) {
    return (vec3){inverse_or_large(direction.x), inverse_or_large(direction.y),
                  inverse_or_large(direction.z)};
}

// Between which distances the ray is between two opposite sides, cut with what is known from the others.
static void cut(double least_side, double most_side, double origin, double inverse, double *enter,
                double *leave) {
    double one = (least_side - origin) * inverse, other = (most_side - origin) * inverse;
    double first = one < other ? one : other, last = one < other ? other : one;
    *enter = first > *enter ? first : *enter;
    *leave = last < *leave ? last : *leave;
}

double hit_box(const box *around, vec3 origin, vec3 inverse, double least, double most) {
    cut(around->least.x, around->most.x, origin.x, inverse.x, &least, &most);
    cut(around->least.y, around->most.y, origin.y, inverse.y, &least, &most);
    cut(around->least.z, around->most.z, origin.z, inverse.z, &least, &most);
    return least <= most ? least : HUGE_VAL;
}
