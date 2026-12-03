// The shapes of a scene, as a ray meets them, in a tree of boxes. A node has a box around all that is below
// it, so a ray that misses the box is done with it. The spheres and the planes are exact, and everything else
// is made of triangles.
#ifndef TREE_H
#define TREE_H

#include <stdint.h>

#include "ray.h"
#include "scene.h"

// One thing that a ray can meet: a triangle in the world, or a whole sphere or plane.
typedef struct {
    vec3 corners[3];
    int object;
    int triangle; // of the mesh of the object, or -1 for an exact shape
    int material;
} piece;

typedef struct {
    box around;
    int first; // the first piece of a leaf, or the second child of a node; the first one is the next node
    int count; // the pieces of a leaf, or 0
} node;

typedef struct {
    const scene *world;
    piece *pieces;
    node *nodes;
    mat4 *inverses; // from the world to the frame of each object
    int piece_count, node_count, depth;
    bool has_glass;
} tree;

// What was counted while the rays were followed.
typedef struct {
    int64_t camera, shadow, reflected, refracted; // rays
    int64_t boxes, shapes;                        // of which it was asked whether a ray meets them
} ray_counts;

// Builds the tree. With `triangles` the spheres and the planes are made of triangles too, as for the
// rasteriser. A sphere with a texture always is, because its exact shape has no texture coordinates.
tree build_tree(const scene *world, bool triangles);
void free_tree(tree *shapes);

// Which shapes matter to a ray.
typedef enum { ALL_SHAPES, OPAQUE_SHAPES, GLASS_SHAPES } shape_choice;

typedef struct {
    double t;
    const piece *of;
    vec3 weights; // of a triangle
} hit;

// The first shape that a ray meets between two distances. False when there is none.
bool find_first(const tree *shapes, const ray *way, double least, double most, shape_choice which, hit *found,
                ray_counts *counts);

// Whether a ray meets anything opaque between two distances, which is faster than finding what is first.
bool is_blocked(const tree *shapes, const ray *way, double least, double most, ray_counts *counts);

// Whether the ray meets this one piece between the distances, and where it does first. `find_first` is this
// for every piece, in an order that asks fewer of them.
bool hit_piece(const tree *shapes, const piece *one, const ray *way, double least, double most, hit *found);

#endif
