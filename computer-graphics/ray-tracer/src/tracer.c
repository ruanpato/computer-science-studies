#include "tracer.h"

#include <pthread.h>
#include <stdatomic.h>

#include "numbers.h"

camera camera_of(const scene *world, double aspect) {
    mat4 view = look_at(world->eye, world->target, (vec3){0, 1, 0});
    double half = sine(world->angle / 2) / cosine(world->angle / 2);
    return (camera){world->eye,
                    {-view.at[2][0], -view.at[2][1], -view.at[2][2]},
                    scale((vec3){view.at[0][0], view.at[0][1], view.at[0][2]}, half * aspect),
                    scale((vec3){view.at[1][0], view.at[1][1], view.at[1][2]}, half)};
}

ray camera_ray(const camera *from, double x, double y) {
    vec3 across = add(scale(from->right, 2 * x - 1), scale(from->up, 1 - 2 * y));
    return (ray){from->eye, add(from->ahead, across)};
}

static vec3 weighted(vec3 a, vec3 b, vec3 c, vec3 weights) {
    return add(add(scale(a, weights.x), scale(b, weights.y)), scale(c, weights.z));
}

surface surface_at(const tree *shapes, const ray *way, const hit *found) {
    const scene *world = shapes->world;
    const piece *one = found->of;
    const object *of = &world->objects[one->object];
    const mat4 *inverse = &shapes->inverses[one->object];
    surface at = {.position = point_on(way, found->t), .look = &world->materials[one->material]};
    if (one->triangle >= 0) {
        const mesh *shape = &world->meshes[of->mesh];
        const triangle *corners = &shape->triangles[one->triangle];
        const vec3 *points = one->corners;
        at.position = weighted(points[0], points[1], points[2], found->weights);
        at.side = normalize(cross(subtract(points[1], points[0]), subtract(points[2], points[0])));
        at.normal = at.side;
        if (corners->normal[0] >= 0 && corners->normal[1] >= 0 && corners->normal[2] >= 0) {
            vec3 normals[3];
            for (int i = 0; i < 3; i++) {
                normals[i] = normalize(transform_normal(inverse, shape->normals[corners->normal[i]]));
            }
            at.normal = normalize(weighted(normals[0], normals[1], normals[2], found->weights));
        }
        if (corners->uv[0] >= 0 && corners->uv[1] >= 0 && corners->uv[2] >= 0) {
            const texture_point *a = &shape->uvs[corners->uv[0]], *b = &shape->uvs[corners->uv[1]],
                                *c = &shape->uvs[corners->uv[2]];
            at.uv.u = found->weights.x * a->u + found->weights.y * b->u + found->weights.z * c->u;
            at.uv.v = found->weights.x * a->v + found->weights.y * b->v + found->weights.z * c->v;
        }
    } else {
        vec3 local = transform_point(inverse, at.position);
        if (of->kind == PLANE_OBJECT) {
            at.uv.u = (local.x / of->size[0] + 0.5) * of->repeat;
            at.uv.v = (0.5 - local.z / of->size[1]) * of->repeat;
            local = (vec3){0, 1, 0};
        }
        at.side = normalize(transform_normal(inverse, local));
        at.normal = at.side;
    }
    at.inside = dot(at.side, way->direction) > 0;
    if (at.inside) {
        at.side = scale(at.side, -1);
        at.normal = scale(at.normal, -1);
    }
    return at;
}

vec3 outside_of(vec3 position, vec3 side) {
    return add(position, scale(side, 1e-9 * (1 + length(position))));
}

static vec3 start_of(const tracing *how, vec3 position, vec3 side) {
    return how->no_offset ? position : outside_of(position, side);
}

vec3 light_that_arrives(const tree *shapes, const tracing *how, const surface *at, const beam *from,
                        ray_counts *counts) {
    vec3 share = {1, 1, 1};
    if (how->no_shadows) {
        return share;
    }
    if (dot(at->side, from->direction) <= 0) {
        return (vec3){0, 0, 0}; // the shape itself is in the way
    }
    ray way = {start_of(how, at->position, at->side), from->direction};
    counts->shadow++;
    if (is_blocked(shapes, &way, 0, from->distance, counts)) {
        return (vec3){0, 0, 0};
    }
    // Each surface of glass on the way takes its colour from the light. It goes on in a straight line.
    double least = 0;
    hit found;
    while (shapes->has_glass &&
           find_first(shapes, &way, least, from->distance, GLASS_SHAPES, &found, counts)) {
        surface glass = surface_at(shapes, &way, &found);
        share = multiply(share, material_color(shapes->world, glass.look, glass.uv));
        least = found.t + 1e-9 * (1 + length(glass.position));
    }
    return share;
}

// The light of Phong at a surface, without the lights that do not reach it.
static received light_at_surface(const tree *shapes, const tracing *how, const surface *at, vec3 to_eye,
                                 ray_counts *counts) {
    const scene *world = shapes->world;
    received sum = {.ambient = ambient_light(world, at->normal)};
    for (int i = 0; i < world->light_count; i++) {
        beam from = light_at(&world->lights[i], at->position);
        if (dot(at->normal, from.direction) > 0) {
            from.color = multiply(from.color, light_that_arrives(shapes, how, at, &from, counts));
            add_beam(&sum, &from, at->normal, to_eye, at->look->exponent);
        }
    }
    return sum;
}

bool refract_ray(vec3 direction, vec3 normal, double ratio, vec3 *refracted) {
    double before = -dot(direction, normal), square = 1 - ratio * ratio * (1 - before * before);
    if (square < 0) {
        return false;
    }
    *refracted = normalize(add(scale(direction, ratio), scale(normal, ratio * before - sqrt(square))));
    return true;
}

double reflected_share(double cosine_before, double cosine_after, double ratio) {
    double across = (ratio * cosine_before - cosine_after) / (ratio * cosine_before + cosine_after),
           along = (ratio * cosine_after - cosine_before) / (ratio * cosine_after + cosine_before);
    return (across * across + along * along) / 2;
}

// What a mirror shows at this point.
static vec3 reflected_light(const tree *shapes, const tracing *how, const surface *at, vec3 to_eye,
                            int bounces, ray_counts *counts) {
    vec3 direction = reflect(to_eye, at->normal);
    if (dot(direction, at->side) <= 0) {
        direction = reflect(to_eye, at->side); // the normal of a smooth mesh can send it into the mesh
    }
    ray way = {start_of(how, at->position, at->side), direction};
    counts->reflected++;
    return follow(shapes, how, &way, 0, HUGE_VAL, bounces, counts);
}

// What comes out of glass: the highlights of the lights, what it reflects and what is behind it.
static vec3 glass_light(const tree *shapes, const tracing *how, const surface *at, vec3 to_eye, int bounces,
                        ray_counts *counts) {
    vec3 sum = {0, 0, 0};
    if (!at->inside) {
        received light = light_at_surface(shapes, how, at, to_eye, counts);
        sum = multiply(at->look->shine, light.highlight);
    }
    double ratio = at->inside ? at->look->glass : 1 / at->look->glass, share = 1;
    vec3 refracted;
    bool goes_through =
        refract_ray(scale(to_eye, -1), at->normal, ratio, &refracted) && dot(refracted, at->side) < 0;
    if (goes_through) {
        share = reflected_share(fabs(dot(to_eye, at->normal)), -dot(refracted, at->normal), ratio);
        ray way = {start_of(how, at->position, scale(at->side, -1)), refracted};
        counts->refracted++;
        vec3 behind = follow(shapes, how, &way, 0, HUGE_VAL, bounces, counts);
        behind = multiply(behind, material_color(shapes->world, at->look, at->uv));
        sum = add(sum, scale(behind, 1 - share));
    }
    return add(sum, scale(reflected_light(shapes, how, at, to_eye, bounces, counts), share));
}

vec3 follow(const tree *shapes, const tracing *how, const ray *way, double least, double most, int bounces,
            ray_counts *counts) {
    hit found;
    if (!find_first(shapes, way, least, most, ALL_SHAPES, &found, counts)) {
        return shapes->world->background;
    }
    surface at = surface_at(shapes, way, &found);
    vec3 to_eye = normalize(scale(way->direction, -1));
    if (at.look->glass > 0 && bounces > 0) {
        return glass_light(shapes, how, &at, to_eye, bounces - 1, counts);
    }
    received light = light_at_surface(shapes, how, &at, to_eye, counts);
    vec3 color = material_color(shapes->world, at.look, at.uv);
    if (at.look->mirror == 0 || bounces == 0) {
        return surface_light(&light, color, at.look->shine);
    }
    vec3 own = surface_light(&light, scale(color, 1 - at.look->mirror), at.look->shine);
    vec3 shown = reflected_light(shapes, how, &at, to_eye, bounces - 1, counts);
    return add(own, scale(shown, at.look->mirror));
}

static void add_counts(ray_counts *sum, const ray_counts *more) {
    sum->camera += more->camera;
    sum->shadow += more->shadow;
    sum->reflected += more->reflected;
    sum->refracted += more->refracted;
    sum->boxes += more->boxes;
    sum->shapes += more->shapes;
}

// What the threads share. Only the number of the next row changes, and each pixel is written by one of them.
typedef struct {
    const tree *shapes;
    const tracing *how;
    camera from;
    image picture;
    atomic_int next_row;
} shared;

typedef struct {
    shared *with;
    ray_counts counts;
    pthread_t thread;
} worker;

// From dark blue, for no work, to yellow and white, for 400 boxes and shapes for each ray of the camera or
// more.
static vec3 work_color(double work) {
    double heat = clamp(work / 400, 0, 1);
    return (vec3){linear_from_srgb(clamp(0.05 + 2.2 * heat, 0, 1)),
                  linear_from_srgb(clamp(2 * heat - 0.4, 0, 1)),
                  linear_from_srgb(clamp(heat < 0.5 ? 0.35 - 0.6 * heat : 3 * heat - 2, 0, 1))};
}

static vec3 trace_pixel(const shared *with, int x, int y, ray_counts *counts) {
    const tree *shapes = with->shapes;
    const tracing *how = with->how;
    const scene *world = shapes->world;
    double wide = (double)how->width * how->samples, high = (double)how->height * how->samples;
    int64_t before = counts->boxes + counts->shapes;
    vec3 sum = {0, 0, 0};
    for (int i = 0; i < how->samples * how->samples; i++) {
        double across = (x * how->samples + i % how->samples + 0.5) / wide,
               down = (y * how->samples + i / how->samples + 0.5) / high;
        ray way = camera_ray(&with->from, across, down);
        counts->camera++;
        sum = add(sum, follow(shapes, how, &way, world->near, world->far, how->bounces, counts));
    }
    double share = 1.0 / (how->samples * how->samples);
    if (how->show_work) {
        return work_color((double)(counts->boxes + counts->shapes - before) * share);
    }
    return scale(sum, share);
}

static void *trace_rows(void *given) {
    worker *self = given;
    const tracing *how = self->with->how;
    ray_counts counts = {0}; // not in the list of the workers, so that the threads do not share a cache line
    int y;
    while ((y = atomic_fetch_add(&self->with->next_row, 1)) < how->height) {
        vec3 *row = self->with->picture.pixels + (size_t)y * (size_t)how->width;
        for (int x = 0; x < how->width; x++) {
            row[x] = trace_pixel(self->with, x, y, &counts);
        }
    }
    self->counts = counts;
    return NULL;
}

image trace(const tree *shapes, const tracing *how, ray_counts *counts) {
    shared with = {.shapes = shapes,
                   .how = how,
                   .from = camera_of(shapes->world, (double)how->width / how->height),
                   .picture = create_image(how->width, how->height)};
    atomic_init(&with.next_row, 0);
    worker workers[MAX_THREADS];
    int started = 1; // the first worker is this thread, and the others may not start
    workers[0].with = &with;
    while (started < how->threads && started < MAX_THREADS) {
        workers[started].with = &with;
        if (pthread_create(&workers[started].thread, NULL, trace_rows, &workers[started]) != 0) {
            break;
        }
        started++;
    }
    trace_rows(&workers[0]);
    *counts = workers[0].counts;
    for (int i = 1; i < started; i++) {
        pthread_join(workers[i].thread, NULL);
        add_counts(counts, &workers[i].counts);
    }
    return with.picture;
}
