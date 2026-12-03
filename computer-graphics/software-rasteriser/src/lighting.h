// The lighting of Phong: light from everywhere, light that a surface spreads by the cosine of Lambert, and a
// highlight around the mirror direction. The sums are in linear light.
#ifndef LIGHTING_H
#define LIGHTING_H

#include "scene.h"

// The light that arrives at a point, in three parts; the highlight already has its power of the cosine.
typedef struct {
    vec3 ambient, diffuse, highlight;
} received;

// What one light of the scene sends to a point: its colour there, and the unit vector and the distance to it.
// A light that is far away is at an infinite distance.
typedef struct {
    vec3 direction, color;
    double distance;
} beam;

beam light_at(const light *source, vec3 point);

// The ambient light on a surface with this normal: `sky` when it faces up, `ground` when it faces down, a mix
// between.
vec3 ambient_light(const scene *world, vec3 normal);

// Adds what one beam gives to a surface. All the directions have length 1 and leave the point.
void add_beam(received *sum, const beam *from, vec3 normal, vec3 to_eye, int exponent);

// Everything that the lights of the scene give to a point, with nothing in the way.
received light_surface(const scene *world, vec3 point, vec3 normal, vec3 to_eye, int exponent);

// The colour of a material at a point of its texture.
vec3 material_color(const scene *world, const material *look, texture_point at);

// The light that leaves a surface with this colour towards the eye.
vec3 surface_light(const received *light, vec3 color, vec3 shine);

#endif
