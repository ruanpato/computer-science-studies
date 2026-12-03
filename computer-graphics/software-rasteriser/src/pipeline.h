// The graphics pipeline, one function for each stage. A stage reads what the one before it left in the frame:
//
//   transform_vertices   the positions and the normals in the world, and the positions in clip space
//   assemble_triangles   what is left of each triangle after clipping and culling, on the screen
//   rasterise            for each pixel, the triangle in front and its depth
//   shade                for each pixel with a triangle, the colour of its point
#ifndef PIPELINE_H
#define PIPELINE_H

#include <stdint.h>

#include "image.h"
#include "scene.h"

// The corners are at whole numbers of 1/256 of a pixel. With a screen of at most MAX_SIDE pixels, and with
// what is more than GUARD times as far from the middle as the border cut away, the edge functions have less
// than 53 bits.
enum { SUBPIXELS = 256, MAX_SIDE = 16384, GUARD = 4 };

// What the picture shows: the scene, or what one stage knows.
typedef enum {
    SHOW_PICTURE,
    SHOW_POINTS,
    SHOW_WIREFRAME,
    SHOW_TRIANGLES,
    SHOW_WEIGHTS,
    SHOW_DEPTH,
    SHOW_OVERDRAW,
    SHOW_NORMALS,
    SHOW_AMBIENT,
    SHOW_DIFFUSE,
    SHOW_HIGHLIGHTS
} view;

typedef struct {
    int width, height;
    view show;
    bool keep_back_faces; // draw what is seen from behind too
    bool flat;            // one light for each triangle, and not for each pixel
    bool affine;          // interpolate on the screen, without the perspective, to see what goes wrong
} settings;

// A triangle on the screen, or a piece of one that was clipped. x goes right and y goes down, in SUBPIXELS.
typedef struct {
    int32_t x[3], y[3];
    int64_t area;         // twice its area, positive
    double depth[3];      // z / w, from -1 at the near plane to 1 at the far one
    double inverse_w[3];  // 1 over the distance to the plane of the eye
    vec3 weights[3];      // how much each corner has of the three corners of the triangle of the mesh
    int object, triangle; // which triangle of which object it comes from
    bool back;            // whether the camera sees its inner side
} screen_triangle;

typedef struct {
    int triangles;     // of the meshes
    int outside;       // with nothing in the view
    int clipped;       // cut by the near plane, or another one
    int back_faces;    // seen from behind and not drawn
    int empty;         // without an area after the rounding of the corners
    int drawn;         // the ones that are left
    int64_t fragments; // pixels covered, counted once for each triangle over them
    int64_t pixels;    // with a triangle in front
} pipeline_counts;

typedef struct {
    int width, height;
    vec3 *positions, *normals; // in the world, for all the objects, one after the other
    vec4 *clip;
    int *first_position, *first_normal; // where the ones of each object begin
    screen_triangle *triangles;
    int triangle_count;
    double *depths;
    int32_t *front;   // the triangle of the screen at each pixel, or -1
    uint32_t *layers; // how many triangles cover each pixel
    pipeline_counts counts;
} frame;

// What the triangle in front has at the middle of a pixel.
typedef struct {
    const screen_triangle *on_screen;
    const triangle *corners;
    vec3 screen_weights; // the barycentric coordinates on the screen
    vec3 weights;        // and the ones of the triangle of the mesh, with the perspective corrected
    vec3 position, normal;
    texture_point uv;
} fragment;

frame create_frame(int width, int height);
void free_frame(frame *drawn);

void transform_vertices(frame *drawn, const scene *world);
void assemble_triangles(frame *drawn, const scene *world, bool keep_back_faces);
void rasterise(frame *drawn);
image shade(const frame *drawn, const scene *world, const settings *how);

// All the stages.
image render(const scene *world, const settings *how, pipeline_counts *counts);

// Gives a triangle of the screen its corners and its area, which is also the result. `rasterise` needs a
// positive one; it is negative when the corners are the other way round.
int64_t set_corners(screen_triangle *piece, const int32_t x[3], const int32_t y[3]);

// Twice the area of the triangle (a, b, p), positive when p is on the inner side of the edge from a to b.
static inline int64_t edge(int32_t ax, int32_t ay, int32_t bx, int32_t by, int32_t px, int32_t py) {
    return (int64_t)(bx - ax) * (py - ay) - (int64_t)(by - ay) * (px - ax);
}

// Whether a pixel exactly on the edge from a to b belongs to the triangle: only on its top and on its left
// edges.
static inline bool owns_edge(int32_t ax, int32_t ay, int32_t bx, int32_t by) {
    return by < ay || (by == ay && bx > ax);
}

// The fragment in front at a pixel. False when there is none.
bool fragment_at(const frame *drawn, const scene *world, const settings *how, int x, int y, fragment *found);

#endif
