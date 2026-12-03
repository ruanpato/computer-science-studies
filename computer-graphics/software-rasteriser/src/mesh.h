// Triangle meshes: the positions, the normals and the texture coordinates are three lists, and each corner of
// a triangle says which ones are its own, as in an OBJ file.
#ifndef MESH_H
#define MESH_H

#include "vec.h"

typedef struct {
    double u, v;
} texture_point;

// The corners are counter-clockwise when the triangle is seen from outside. A corner without a normal has -1,
// and then the triangle is flat; a corner without a point of the texture has -1 too.
typedef struct {
    int position[3], normal[3], uv[3];
    int material;
} triangle;

typedef struct {
    vec3 *positions, *normals;
    texture_point *uvs;
    triangle *triangles;
    int position_count, normal_count, uv_count, triangle_count;
} mesh;

void add_position(mesh *shape, vec3 position);
void add_normal(mesh *shape, vec3 normal);
void add_uv(mesh *shape, double u, double v);
void add_triangle(mesh *shape, triangle corners);
void free_mesh(mesh *shape);

// The shapes of computer-graphics/threejs-scene, with the same triangles as the ones of three.js, centred on
// the origin.
mesh box_mesh(vec3 size, int material);
mesh cylinder_mesh(double top, double bottom, double height, int around, int material);
mesh sphere_mesh(double radius, int around, int down, int material);

// A rectangle on the ground that faces up, with the texture repeated `repeat` times along each side.
mesh plane_mesh(double width, double depth, double repeat, int material);

#endif
