#include "mesh.h"

#include <stdlib.h>

#include "numbers.h"
#include "support.h"

void add_position(mesh *shape, vec3 position) {
    shape->positions = with_room(shape->positions, shape->position_count, sizeof(vec3));
    shape->positions[shape->position_count++] = position;
}

void add_normal(mesh *shape, vec3 normal) {
    shape->normals = with_room(shape->normals, shape->normal_count, sizeof(vec3));
    shape->normals[shape->normal_count++] = normal;
}

void add_uv(mesh *shape, double u, double v) {
    shape->uvs = with_room(shape->uvs, shape->uv_count, sizeof(texture_point));
    shape->uvs[shape->uv_count++] = (texture_point){u, v};
}

void add_triangle(mesh *shape, triangle corners) {
    shape->triangles = with_room(shape->triangles, shape->triangle_count, sizeof(triangle));
    shape->triangles[shape->triangle_count++] = corners;
}

void free_mesh(mesh *shape) {
    free(shape->positions);
    free(shape->normals);
    free(shape->uvs);
    free(shape->triangles);
    *shape = (mesh){0};
}

// One vertex with a position, a normal and a point of the texture that share its number. Returns the number.
static int add_vertex(mesh *shape, vec3 position, vec3 normal, double u, double v) {
    add_position(shape, position);
    add_normal(shape, normal);
    add_uv(shape, u, v);
    return shape->position_count - 1;
}

static void add_face(mesh *shape, int a, int b, int c, int material) {
    add_triangle(shape, (triangle){{a, b, c}, {a, b, c}, {a, b, c}, material});
}

mesh box_mesh(vec3 size, int material) {
    static const vec3 OUTWARDS[] = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};
    mesh shape = {0};
    for (int side = 0; side < 6; side++) {
        vec3 normal = OUTWARDS[side];
        // `right` and `up` as they are for someone who looks at the side from outside.
        vec3 up = normal.y != 0 ? (vec3){0, 0, -normal.y} : (vec3){0, 1, 0};
        vec3 right = cross(up, normal);
        int first = shape.position_count;
        for (int corner = 0; corner < 4; corner++) {
            double u = corner == 1 || corner == 2, v = corner >= 2;
            vec3 at = add(normal, add(scale(right, 2 * u - 1), scale(up, 2 * v - 1)));
            add_vertex(&shape, multiply(at, scale(size, 0.5)), normal, u, v);
        }
        add_face(&shape, first, first + 1, first + 2, material);
        add_face(&shape, first, first + 2, first + 3, material);
    }
    return shape;
}

// A flat end of a cylinder, at the height `y`, that faces up or down.
static void add_cap(mesh *shape, double radius, double y, int around, int material) {
    vec3 normal = {0, y > 0 ? 1 : -1, 0};
    int center = add_vertex(shape, (vec3){0, y, 0}, normal, 0.5, 0.5);
    for (int i = 0; i <= around; i++) {
        double angle = 360.0 * (i % around) / around, s = sine(angle), c = cosine(angle);
        int corner =
            add_vertex(shape, (vec3){radius * s, y, radius * c}, normal, 0.5 + 0.5 * s, 0.5 + 0.5 * c);
        if (i > 0) {
            add_face(shape, center, y > 0 ? corner - 1 : corner, y > 0 ? corner : corner - 1, material);
        }
    }
}

mesh cylinder_mesh(double top, double bottom, double height, int around, int material) {
    mesh shape = {0};
    double slope = (bottom - top) / height;
    for (int i = 0; i <= around; i++) {
        double angle = 360.0 * (i % around) / around, s = sine(angle), c = cosine(angle),
               u = (double)i / around;
        vec3 normal = normalize((vec3){s, slope, c});
        int above = add_vertex(&shape, (vec3){top * s, height / 2, top * c}, normal, u, 1);
        int below = add_vertex(&shape, (vec3){bottom * s, -height / 2, bottom * c}, normal, u, 0);
        if (i > 0) {
            if (top > 0) {
                add_face(&shape, above - 2, below - 2, above, material);
            }
            if (bottom > 0) {
                add_face(&shape, below - 2, below, above, material);
            }
        }
    }
    if (top > 0) {
        add_cap(&shape, top, height / 2, around, material);
    }
    if (bottom > 0) {
        add_cap(&shape, bottom, -height / 2, around, material);
    }
    return shape;
}

mesh sphere_mesh(double radius, int around, int down, int material) {
    mesh shape = {0};
    for (int i = 0; i <= down; i++) {
        double pole = 180.0 * i / down, ring = sine(pole), y = cosine(pole);
        for (int j = 0; j <= around; j++) {
            double angle = 360.0 * (j % around) / around;
            vec3 normal = {-cosine(angle) * ring, y, sine(angle) * ring};
            int corner =
                add_vertex(&shape, scale(normal, radius), normal, (double)j / around, 1 - (double)i / down);
            if (i > 0 && j > 0) {
                int above = corner - around - 1;
                if (i > 1) {
                    add_face(&shape, above, above - 1, corner, material);
                }
                if (i < down) {
                    add_face(&shape, above - 1, corner - 1, corner, material);
                }
            }
        }
    }
    return shape;
}

mesh plane_mesh(double width, double depth, double repeat, int material) {
    mesh shape = {0};
    vec3 up = {0, 1, 0};
    add_vertex(&shape, (vec3){-width / 2, 0, depth / 2}, up, 0, 0);
    add_vertex(&shape, (vec3){width / 2, 0, depth / 2}, up, repeat, 0);
    add_vertex(&shape, (vec3){width / 2, 0, -depth / 2}, up, repeat, repeat);
    add_vertex(&shape, (vec3){-width / 2, 0, -depth / 2}, up, 0, repeat);
    add_face(&shape, 0, 1, 2, material);
    add_face(&shape, 0, 2, 3, material);
    return shape;
}
