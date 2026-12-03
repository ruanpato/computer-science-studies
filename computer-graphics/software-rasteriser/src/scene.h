// What a picture shows: a camera, lights, materials, textures and placed meshes, read from a text file. A
// line has a word and its values; lengths are in metres, angles in degrees, colours are #rrggbb in sRGB, and
// y points up.
//
//   camera EX EY EZ  TX TY TZ  ANGLE   from E to T, with a vertical angle of view
//   clip NEAR FAR                      the distances at which the view begins and ends (0.1 and 200)
//   background COLOR
//   ambient SKY GROUND STRENGTH        light from everywhere: SKY from above, GROUND from below
//   sun X Y Z COLOR STRENGTH           light from far away, in the direction of (X, Y, Z)
//   lamp X Y Z COLOR STRENGTH          light from a point, weaker with the square of the distance
//   texture NAME                       a picture in text, made by the lines that follow:
//   pixel CHARACTER COLOR                a character of the rows and its colour
//   row CHARACTERS                       a row of the picture, from the top one down
//   material NAME COLOR [texture NAME] [shine COLOR EXPONENT] [mirror SHARE] [glass INDEX]
//   shine COLOR EXPONENT               for what has a `color` in the lines below and not a material
//   box WIDTH HEIGHT DEPTH             the shapes, each with the options that are below
//   cylinder TOP BOTTOM HEIGHT
//   sphere RADIUS
//   plane WIDTH DEPTH
//   mesh FILE                          an OBJ file, with the same options
//   group ... end                      what is between them is placed in the frame of the group
//   include FILE                       the lines of another file, here
//
// `mirror` is the share of the light that a surface reflects as a mirror, from 0 to 1, and `glass` says that
// what is inside is transparent, with this index of refraction. They are for a program that follows rays; the
// rasteriser draws the colour of the material.
//
// The options go at the end of the line of a shape, a mesh or a group:
//
//   at X Y Z, turn X Y Z, stretch X Y Z    place it: stretched first, then turned, then moved
//   color COLOR, material NAME             what it looks like
//   detail AROUND [DOWN]                   how many faces a cylinder or a sphere has
//   repeat TIMES                           how often a plane repeats its texture
//
// The names of the files are relative to the file that has them.
#ifndef SCENE_H
#define SCENE_H

#include "mesh.h"
#include "support.h"
#include "vec.h"

enum { NAME_LENGTH = 64 };

typedef struct {
    char name[NAME_LENGTH];
    int width, height;
    vec3 palette[128]; // the colour of each character, in linear light
    bool known[128];
    vec3 *texels; // from the top row to the bottom one
} texture;

typedef struct {
    char name[NAME_LENGTH];
    vec3 color;   // the share of the light that the surface spreads in all directions
    vec3 shine;   // the share that it gives back as a highlight
    int exponent; // the higher it is, the narrower the highlight
    int texture;  // whose colour multiplies `color`, or -1
    double mirror;
    double glass; // the index of refraction, or 0 for what is opaque
} material;

typedef struct {
    bool far_away; // a sun: `at` is a direction of length 1 towards it, and not a place
    vec3 at;
    vec3 color; // times the strength
} light;

// Every object has a mesh. A sphere and a plane also keep what their meshes stand for, for a program that can
// do without the triangles.
typedef enum { MESH_OBJECT, SPHERE_OBJECT, PLANE_OBJECT } object_kind;

typedef struct {
    mat4 model; // from the frame of the mesh to the world
    int mesh;
    object_kind kind;
    double size[2]; // the radius, or the width and the depth
    double repeat;  // of the texture of a plane
    int material;   // of a sphere or of a plane
} object;

typedef struct {
    vec3 eye, target;
    double angle, near, far;
    vec3 background, sky, ground;
    light *lights;
    material *materials;
    texture *textures;
    mesh *meshes;
    object *objects;
    int light_count, material_count, texture_count, mesh_count, object_count;
} scene;

// Reads a scene. A file whose name does not end with .scene is read as an OBJ file, and the camera sees all
// of it. When it returns false there is nothing to free.
bool load_scene(scene *world, const char *path, error *problem);
void free_scene(scene *world);

// Takes the camera around its target, to the right of who looks, at the same height.
void orbit_camera(scene *world, double degrees);

// The number of the material or of the texture with this name, or -1.
int find_material(const scene *world, const char *name);
int find_texture(const scene *world, const char *name);

// The number of a new material with one colour and no highlight.
int add_material(scene *world, const char *name, vec3 color);

// "#rrggbb" in linear light.
bool read_color(const char *word, vec3 *color);

// The colour of a texture at a point: it repeats, v points up, and each texel is a square with one colour.
vec3 texture_color(const texture *picture, double u, double v);

#endif
