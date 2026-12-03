// The light that comes to the camera, found by following rays backwards: from the eye to the first surface,
// and from there to the lights, to what a mirror shows and to what is behind glass.
#ifndef TRACER_H
#define TRACER_H

#include "image.h"
#include "lighting.h"
#include "tree.h"

enum { MAX_BOUNCES = 16, MAX_THREADS = 256 };

typedef struct {
    int width, height;
    int samples;     // on each side of a pixel
    int bounces;     // how many times a ray may be reflected or refracted; after that, what it meets has its
                     // own colour only
    int threads;     // they draw rows of the same picture
    bool no_shadows; // every light reaches every surface, as in the rasteriser
    bool no_offset;  // start the new rays exactly on the surface, to see what goes wrong
    bool show_work;  // how many boxes and shapes were asked in each pixel, in place of the picture
} tracing;

// The eye, the way ahead, of length 1, and the ways from the middle of the picture to its right and to its
// top, one step ahead of the eye.
typedef struct {
    vec3 eye, ahead, right, up;
} camera;

// The camera of a scene, for a picture that is `aspect` times as wide as it is high.
camera camera_of(const scene *world, double aspect);

// The ray through a point of the picture: (0, 0) is its top left corner and (1, 1) the bottom right one. Its
// t is the distance to the plane of the eye, so the view goes from t = near to t = far.
ray camera_ray(const camera *from, double x, double y);

// What a ray finds. The normals have length 1 and look to the side that the ray comes from.
typedef struct {
    vec3 position;
    vec3 normal; // for the light: between the corners of a smooth mesh it changes little by little
    vec3 side;   // perpendicular to the surface
    texture_point uv;
    const material *look;
    bool inside; // the ray comes from inside the shape
} surface;

surface surface_at(const tree *shapes, const ray *way, const hit *found);

// The point from which a ray may leave a surface to the side of `side`: a little way out. The position is
// rounded, and can be behind the surface, which would then be the first thing that the ray meets.
vec3 outside_of(vec3 position, vec3 side);

// How much of the light of each colour gets from a point of a surface to a lamp or to the sun: 0 for what is
// in the shadow of something opaque, and the colour of the glass for what is behind glass.
vec3 light_that_arrives(const tree *shapes, const tracing *how, const surface *at, const beam *from,
                        ray_counts *counts);

// The direction of a ray of light, of length 1, after it goes into a material with a normal of length 1 on
// the side that it comes from; `ratio` is the index of refraction that it leaves over the one that it enters.
// False when all of it is reflected.
bool refract_ray(vec3 direction, vec3 normal, double ratio, vec3 *refracted);

// The share of the light that glass reflects, by the equations of Fresnel, for light without a polarisation.
// The cosines are of the angles with the normal on the two sides.
double reflected_share(double cosine_before, double cosine_after, double ratio);

// The light that comes along a ray, which may be reflected or refracted `bounces` more times.
vec3 follow(const tree *shapes, const tracing *how, const ray *way, double least, double most, int bounces,
            ray_counts *counts);

// Draws the picture. It has the same bytes with any number of threads.
image trace(const tree *shapes, const tracing *how, ray_counts *counts);

#endif
