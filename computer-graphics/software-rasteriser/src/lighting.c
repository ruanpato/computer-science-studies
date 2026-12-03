#include "lighting.h"

#include "numbers.h"

beam light_at(const light *source, vec3 point) {
    if (source->far_away) {
        return (beam){source->at, source->color, HUGE_VAL};
    }
    vec3 way = subtract(source->at, point);
    double square = dot(way, way);
    if (square == 0) {
        return (beam){{0, 0, 0}, {0, 0, 0}, 0}; // the surface is the lamp
    }
    return (beam){normalize(way), scale(source->color, 1 / square), sqrt(square)};
}

vec3 ambient_light(const scene *world, vec3 normal) {
    double up = 0.5 + 0.5 * normal.y;
    return add(scale(world->sky, up), scale(world->ground, 1 - up));
}

void add_beam(received *sum, const beam *from, vec3 normal, vec3 to_eye, int exponent) {
    double facing = dot(normal, from->direction);
    if (facing <= 0) {
        return; // the light is behind the surface
    }
    sum->diffuse = add(sum->diffuse, scale(from->color, facing));
    double towards_eye = dot(reflect(from->direction, normal), to_eye);
    if (towards_eye > 0) {
        sum->highlight = add(sum->highlight, scale(from->color, power(towards_eye, exponent)));
    }
}

received light_surface(const scene *world, vec3 point, vec3 normal, vec3 to_eye, int exponent) {
    received sum = {.ambient = ambient_light(world, normal)};
    for (int i = 0; i < world->light_count; i++) {
        beam from = light_at(&world->lights[i], point);
        add_beam(&sum, &from, normal, to_eye, exponent);
    }
    return sum;
}

vec3 material_color(const scene *world, const material *look, texture_point at) {
    if (look->texture < 0) {
        return look->color;
    }
    return multiply(look->color, texture_color(&world->textures[look->texture], at.u, at.v));
}

vec3 surface_light(const received *light, vec3 color, vec3 shine) {
    return add(multiply(color, add(light->ambient, light->diffuse)), multiply(shine, light->highlight));
}
