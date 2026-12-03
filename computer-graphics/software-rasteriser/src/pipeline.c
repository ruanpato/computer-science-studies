#include "pipeline.h"

#include <stdlib.h>

#include "lighting.h"
#include "numbers.h"

enum { PLANES = 6, MAX_CORNERS = 3 + PLANES };

// A corner during the clipping: where it is in clip space, and how much it has of each corner of its
// triangle.
typedef struct {
    vec4 at;
    vec3 weights;
} clip_corner;

frame create_frame(int width, int height) {
    size_t pixels = (size_t)width * (size_t)height;
    return (frame){.width = width,
                   .height = height,
                   .depths = allocate(pixels, sizeof(double)),
                   .front = allocate(pixels, sizeof(int32_t)),
                   .layers = allocate(pixels, sizeof(uint32_t))};
}

void free_frame(frame *drawn) {
    free(drawn->positions);
    free(drawn->normals);
    free(drawn->clip);
    free(drawn->first_position);
    free(drawn->first_normal);
    free(drawn->triangles);
    free(drawn->depths);
    free(drawn->front);
    free(drawn->layers);
    *drawn = (frame){0};
}

// Stage 1: model, view and projection.
void transform_vertices(frame *drawn, const scene *world) {
    size_t positions = 0, normals = 0;
    for (int i = 0; i < world->object_count; i++) {
        positions += (size_t)world->meshes[world->objects[i].mesh].position_count;
        normals += (size_t)world->meshes[world->objects[i].mesh].normal_count;
    }
    drawn->positions = allocate(positions, sizeof(vec3));
    drawn->normals = allocate(normals, sizeof(vec3));
    drawn->clip = allocate(positions, sizeof(vec4));
    drawn->first_position = allocate((size_t)world->object_count, sizeof(int));
    drawn->first_normal = allocate((size_t)world->object_count, sizeof(int));

    mat4 view = look_at(world->eye, world->target, (vec3){0, 1, 0});
    mat4 projection =
        perspective(world->angle, (double)drawn->width / drawn->height, world->near, world->far);
    mat4 camera = matrix_product(&projection, &view);
    int position = 0, normal = 0;
    for (int i = 0; i < world->object_count; i++) {
        const object *placed = &world->objects[i];
        const mesh *shape = &world->meshes[placed->mesh];
        mat4 inverse = identity();
        invert_affine(&placed->model, &inverse);
        drawn->first_position[i] = position;
        drawn->first_normal[i] = normal;
        for (int j = 0; j < shape->position_count; j++) {
            vec3 at = transform_point(&placed->model, shape->positions[j]);
            drawn->positions[position] = at;
            drawn->clip[position++] = transform(&camera, (vec4){at.x, at.y, at.z, 1});
        }
        for (int j = 0; j < shape->normal_count; j++) {
            drawn->normals[normal++] = normalize(transform_normal(&inverse, shape->normals[j]));
        }
    }
}

// How far inside a plane of the view a point is: negative when it is outside. With `guard` = 1 the planes are
// the ones of the view; a larger number moves the four at the sides away from the middle.
static double inside(vec4 at, int plane, double guard) {
    switch (plane) {
    case 0:
        return at.w + at.z; // near
    case 1:
        return at.w - at.z; // far
    case 2:
        return guard * at.w + at.x;
    case 3:
        return guard * at.w - at.x;
    case 4:
        return guard * at.w + at.y;
    default:
        return guard * at.w - at.y;
    }
}

// The point where the way from `in`, which is inside the plane, to `out` goes through it. The way always
// starts inside, so two triangles that share the edge find the same point, to the last bit.
static clip_corner cross_plane(const clip_corner *in, const clip_corner *out, double in_distance,
                               double out_distance) {
    double part = in_distance / (in_distance - out_distance);
    vec4 a = in->at, b = out->at;
    return (clip_corner){{a.x + part * (b.x - a.x), a.y + part * (b.y - a.y), a.z + part * (b.z - a.z),
                          a.w + part * (b.w - a.w)},
                         add(in->weights, scale(subtract(out->weights, in->weights), part))};
}

// Cuts a convex polygon with one plane (Sutherland and Hodgman). Returns the number of corners of what is
// inside.
static int clip_polygon(const clip_corner *from, int count, int plane, clip_corner *to) {
    int kept = 0;
    for (int i = 0; i < count; i++) {
        const clip_corner *corner = &from[i], *next = &from[(i + 1) % count];
        double here = inside(corner->at, plane, GUARD), there = inside(next->at, plane, GUARD);
        if (here >= 0) {
            to[kept++] = *corner;
        }
        if (here >= 0 && there < 0) {
            to[kept++] = cross_plane(corner, next, here, there);
        } else if (here < 0 && there >= 0) {
            to[kept++] = cross_plane(next, corner, there, here);
        }
    }
    return kept;
}

int64_t set_corners(screen_triangle *piece, const int32_t x[3], const int32_t y[3]) {
    piece->area = edge(x[0], y[0], x[1], y[1], x[2], y[2]);
    for (int i = 0; i < 3; i++) {
        piece->x[i] = x[i];
        piece->y[i] = y[i];
    }
    return piece->area;
}

// The division by w and the pixels of the screen. False when the numbers of the scene were too large to be
// kept.
static bool project(const frame *drawn, const clip_corner *corner, int32_t *x, int32_t *y, double *depth) {
    if (!(corner->at.w > 0)) {
        return false;
    }
    double right = corner->at.x / corner->at.w, up = corner->at.y / corner->at.w;
    if (!(fabs(right) <= GUARD + 0.5 && fabs(up) <= GUARD + 0.5)) {
        return false;
    }
    *x = (int32_t)floor((right + 1) / 2 * drawn->width * SUBPIXELS + 0.5);
    *y = (int32_t)floor((1 - up) / 2 * drawn->height * SUBPIXELS + 0.5);
    *depth = corner->at.z / corner->at.w;
    return true;
}

// What became of a piece of a triangle.
typedef enum { EMPTY, BACK, DRAWN } outcome;

static outcome add_piece(frame *drawn, const clip_corner *const corners[3], int object, int triangle,
                         bool keep_back) {
    screen_triangle piece = {.object = object, .triangle = triangle};
    int32_t x[3], y[3];
    double depth[3];
    for (int i = 0; i < 3; i++) {
        if (!project(drawn, corners[i], &x[i], &y[i], &depth[i])) {
            return EMPTY;
        }
    }
    // Counter-clockwise is the other way round where y goes down, so a triangle seen from outside has a
    // negative area.
    int64_t area = edge(x[0], y[0], x[1], y[1], x[2], y[2]);
    if (area == 0) {
        return EMPTY;
    }
    piece.back = area > 0;
    if (piece.back && !keep_back) {
        return BACK;
    }
    int order[3] = {0, piece.back ? 1 : 2, piece.back ? 2 : 1};
    set_corners(&piece, (int32_t[3]){x[order[0]], x[order[1]], x[order[2]]},
                (int32_t[3]){y[order[0]], y[order[1]], y[order[2]]});
    for (int i = 0; i < 3; i++) {
        piece.depth[i] = depth[order[i]];
        piece.inverse_w[i] = 1 / corners[order[i]]->at.w;
        piece.weights[i] = corners[order[i]]->weights;
    }
    drawn->triangles = with_room(drawn->triangles, drawn->triangle_count, sizeof piece);
    drawn->triangles[drawn->triangle_count++] = piece;
    return DRAWN;
}

// Whether the three corners are outside the same plane of the view, so that nothing of the triangle can be
// seen.
static bool is_outside(const clip_corner corners[3]) {
    for (int plane = 0; plane < PLANES; plane++) {
        if (inside(corners[0].at, plane, 1) < 0 && inside(corners[1].at, plane, 1) < 0 &&
            inside(corners[2].at, plane, 1) < 0) {
            return true;
        }
    }
    return false;
}

static void assemble_triangle(frame *drawn, const vec4 *clip, const triangle *corners, int object, int number,
                              bool keep_back) {
    pipeline_counts *counts = &drawn->counts;
    clip_corner polygons[2][MAX_CORNERS] = {{{clip[corners->position[0]], {1, 0, 0}},
                                             {clip[corners->position[1]], {0, 1, 0}},
                                             {clip[corners->position[2]], {0, 0, 1}}}};
    const clip_corner *polygon = polygons[0];
    int count = 3;
    counts->triangles++;
    if (is_outside(polygon)) {
        counts->outside++;
        return;
    }
    bool cut = false;
    for (int plane = 0; plane < PLANES; plane++) {
        bool crossed = false;
        for (int i = 0; i < count; i++) {
            crossed = crossed || inside(polygon[i].at, plane, GUARD) < 0;
        }
        if (crossed) {
            clip_corner *to = polygon == polygons[0] ? polygons[1] : polygons[0];
            count = clip_polygon(polygon, count, plane, to);
            polygon = to;
            cut = true;
        }
    }
    if (count < 3) {
        counts->outside++;
        return;
    }
    counts->clipped += cut;
    outcome best = EMPTY;
    for (int i = 2; i < count; i++) {
        const clip_corner *const piece[3] = {&polygon[0], &polygon[i - 1], &polygon[i]};
        outcome one = add_piece(drawn, piece, object, number, keep_back);
        best = one > best ? one : best;
    }
    counts->empty += best == EMPTY;
    counts->back_faces += best == BACK;
    counts->drawn += best == DRAWN;
}

// Stage 2: clipping, the division by w, back-face culling and the pixels of the screen.
void assemble_triangles(frame *drawn, const scene *world, bool keep_back_faces) {
    for (int i = 0; i < world->object_count; i++) {
        const mesh *shape = &world->meshes[world->objects[i].mesh];
        for (int j = 0; j < shape->triangle_count; j++) {
            assemble_triangle(drawn, drawn->clip + drawn->first_position[i], &shape->triangles[j], i, j,
                              keep_back_faces);
        }
    }
}

// The first and the last pixel, of `count`, whose middles are between two places of the screen.
static void middles_between(int32_t from, int32_t to, int count, int *first, int *last) {
    const int HALF = SUBPIXELS / 2;
    *first = from <= HALF ? 0 : (from - HALF + SUBPIXELS - 1) / SUBPIXELS;
    *last = to < HALF ? -1 : (to - HALF) / SUBPIXELS;
    *last = *last < count ? *last : count - 1;
}

static int32_t least(const int32_t v[3]) {
    int32_t two = v[0] < v[1] ? v[0] : v[1];
    return two < v[2] ? two : v[2];
}

static int32_t most(const int32_t v[3]) {
    int32_t two = v[0] > v[1] ? v[0] : v[1];
    return two > v[2] ? two : v[2];
}

static void rasterise_triangle(frame *drawn, int number) {
    const screen_triangle *piece = &drawn->triangles[number];
    int left, right, top, bottom;
    middles_between(least(piece->x), most(piece->x), drawn->width, &left, &right);
    middles_between(least(piece->y), most(piece->y), drawn->height, &top, &bottom);
    if (left > right || top > bottom) {
        return;
    }
    // The edge function of the side opposite to each corner, at the first pixel, and what it gains with each
    // step.
    int64_t row[3], along[3], down[3], limit[3];
    for (int i = 0; i < 3; i++) {
        int a = (i + 1) % 3, b = (i + 2) % 3;
        int32_t ax = piece->x[a], ay = piece->y[a], bx = piece->x[b], by = piece->y[b];
        row[i] = edge(ax, ay, bx, by, left * SUBPIXELS + SUBPIXELS / 2, top * SUBPIXELS + SUBPIXELS / 2);
        along[i] = -(int64_t)(by - ay) * SUBPIXELS;
        down[i] = (int64_t)(bx - ax) * SUBPIXELS;
        limit[i] = owns_edge(ax, ay, bx, by) ? 0 : 1;
    }
    for (int y = top; y <= bottom; y++) {
        int64_t at[3] = {row[0], row[1], row[2]};
        size_t pixel = (size_t)y * (size_t)drawn->width + (size_t)left;
        for (int x = left; x <= right; x++, pixel++) {
            if (at[0] >= limit[0] && at[1] >= limit[1] && at[2] >= limit[2]) {
                // z / w is a plane on the screen, so it is interpolated without the perspective.
                double depth = ((double)at[0] * piece->depth[0] + (double)at[1] * piece->depth[1] +
                                (double)at[2] * piece->depth[2]) /
                               (double)piece->area;
                drawn->layers[pixel]++;
                drawn->counts.fragments++;
                if (depth < drawn->depths[pixel]) {
                    drawn->depths[pixel] = depth;
                    drawn->front[pixel] = number;
                }
            }
            for (int i = 0; i < 3; i++) {
                at[i] += along[i];
            }
        }
        for (int i = 0; i < 3; i++) {
            row[i] += down[i];
        }
    }
}

// Stage 3: coverage and the z-buffer. Of two triangles with the same depth, the first one stays.
void rasterise(frame *drawn) {
    size_t pixels = (size_t)drawn->width * (size_t)drawn->height;
    for (size_t i = 0; i < pixels; i++) {
        drawn->depths[i] = HUGE_VAL;
        drawn->front[i] = -1;
        drawn->layers[i] = 0;
    }
    for (int i = 0; i < drawn->triangle_count; i++) {
        rasterise_triangle(drawn, i);
    }
    for (size_t i = 0; i < pixels; i++) {
        drawn->counts.pixels += drawn->front[i] >= 0;
    }
}

static vec3 mix(const vec3 *values, const int corners[3], vec3 weights) {
    return add(scale(values[corners[0]], weights.x),
               add(scale(values[corners[1]], weights.y), scale(values[corners[2]], weights.z)));
}

// The normal of the plane of a triangle, on the side from which its corners are counter-clockwise.
static vec3 face_normal(const vec3 *positions, const int corners[3]) {
    vec3 a = positions[corners[0]];
    return normalize(cross(subtract(positions[corners[1]], a), subtract(positions[corners[2]], a)));
}

bool fragment_at(const frame *drawn, const scene *world, const settings *how, int x, int y, fragment *found) {
    int32_t number = drawn->front[(size_t)y * (size_t)drawn->width + (size_t)x];
    if (number < 0) {
        return false;
    }
    const screen_triangle *piece = &drawn->triangles[number];
    const mesh *shape = &world->meshes[world->objects[piece->object].mesh];
    const triangle *corners = &shape->triangles[piece->triangle];
    double share[3], sum = 0;
    for (int i = 0; i < 3; i++) {
        int a = (i + 1) % 3, b = (i + 2) % 3;
        share[i] = (double)edge(piece->x[a], piece->y[a], piece->x[b], piece->y[b],
                                x * SUBPIXELS + SUBPIXELS / 2, y * SUBPIXELS + SUBPIXELS / 2) /
                   (double)piece->area;
    }
    found->screen_weights = (vec3){share[0], share[1], share[2]};
    for (int i = 0; i < 3; i++) {
        share[i] *= how->affine ? 1 : piece->inverse_w[i];
        sum += share[i];
    }
    found->weights =
        add(scale(piece->weights[0], share[0] / sum),
            add(scale(piece->weights[1], share[1] / sum), scale(piece->weights[2], share[2] / sum)));
    found->on_screen = piece;
    found->corners = corners;

    const vec3 *positions = drawn->positions + drawn->first_position[piece->object];
    found->position = mix(positions, corners->position, found->weights);
    if (how->flat || corners->normal[0] < 0 || corners->normal[1] < 0 || corners->normal[2] < 0) {
        found->normal = face_normal(positions, corners->position);
    } else {
        const vec3 *normals = drawn->normals + drawn->first_normal[piece->object];
        found->normal = normalize(mix(normals, corners->normal, found->weights));
    }
    if (piece->back) {
        found->normal = scale(found->normal, -1);
    }
    found->uv = (texture_point){0, 0};
    if (corners->uv[0] >= 0 && corners->uv[1] >= 0 && corners->uv[2] >= 0) {
        const texture_point *a = &shape->uvs[corners->uv[0]], *b = &shape->uvs[corners->uv[1]],
                            *c = &shape->uvs[corners->uv[2]];
        vec3 weights = found->weights;
        found->uv.u = weights.x * a->u + weights.y * b->u + weights.z * c->u;
        found->uv.v = weights.x * a->v + weights.y * b->v + weights.z * c->v;
    }
    return true;
}

// The light of a fragment. With flat shading it is the light of the middle of the triangle, the same for all
// of it.
static vec3 lit(const frame *drawn, const scene *world, const settings *how, const fragment *at) {
    const material *look = &world->materials[at->corners->material];
    vec3 point = at->position;
    if (how->flat) {
        const vec3 *positions = drawn->positions + drawn->first_position[at->on_screen->object];
        point = mix(positions, at->corners->position, (vec3){1.0 / 3, 1.0 / 3, 1.0 / 3});
    }
    vec3 to_eye = normalize(subtract(world->eye, point));
    received light = light_surface(world, point, at->normal, to_eye, look->exponent);
    vec3 nothing = {0, 0, 0};
    if (how->show != SHOW_PICTURE) {
        light.ambient = how->show == SHOW_AMBIENT ? light.ambient : nothing;
        light.diffuse = how->show == SHOW_DIFFUSE ? light.diffuse : nothing;
        light.highlight = how->show == SHOW_HIGHLIGHTS ? light.highlight : nothing;
    }
    return surface_light(&light, material_color(world, look, at->uv), look->shine);
}

// A colour whose levels on the screen are these shares of the way from dark to light.
static vec3 shown(double red, double green, double blue) {
    return (vec3){linear_from_srgb(clamp(red, 0, 1)), linear_from_srgb(clamp(green, 0, 1)),
                  linear_from_srgb(clamp(blue, 0, 1))};
}

// One colour for each triangle: the bits of its number, mixed by a multiplication, so that neighbours look
// different.
static vec3 number_color(const screen_triangle *piece) {
    uint32_t bits = ((uint32_t)piece->object * 7919u + (uint32_t)piece->triangle + 1u) * 2654435761u;
    return shown(0.25 + 0.75 * (bits >> 24) / 255, 0.25 + 0.75 * (bits >> 16 & 255) / 255,
                 0.25 + 0.75 * (bits >> 8 & 255) / 255);
}

// Whether a side of the triangle passes less than 0.6 pixels from the middle of the pixel.
static bool near_side(const fragment *at) {
    const screen_triangle *piece = at->on_screen;
    const double shares[3] = {at->screen_weights.x, at->screen_weights.y, at->screen_weights.z};
    for (int i = 0; i < 3; i++) {
        double wide = piece->x[(i + 2) % 3] - piece->x[(i + 1) % 3],
               high = piece->y[(i + 2) % 3] - piece->y[(i + 1) % 3];
        if (shares[i] * (double)piece->area < 0.6 * SUBPIXELS * sqrt(wide * wide + high * high)) {
            return true;
        }
    }
    return false;
}

// What the pictures of the stages show where there is a triangle. `nearest` and `farthest` are the limits of
// the z-buffer.
static vec3 stage_color(const frame *drawn, const fragment *at, view show, size_t pixel, double nearest,
                        double farthest) {
    switch (show) {
    case SHOW_WIREFRAME:
        return near_side(at) ? shown(0.1, 0.2, 0.4) : shown(0.95, 0.95, 0.92);
    case SHOW_TRIANGLES:
        return number_color(at->on_screen);
    case SHOW_WEIGHTS:
        return shown(at->weights.x, at->weights.y, at->weights.z);
    case SHOW_DEPTH: {
        double light = farthest > nearest ? (farthest - drawn->depths[pixel]) / (farthest - nearest) : 1;
        return shown(0.1 + 0.9 * light, 0.1 + 0.9 * light, 0.1 + 0.9 * light);
    }
    case SHOW_OVERDRAW: {
        double layers = drawn->layers[pixel] / 8.0;
        return shown(0.15 + layers, 0.05 + 0.7 * layers, 0.25 + 0.3 * layers);
    }
    default:
        return shown(0.5 + 0.5 * at->normal.x, 0.5 + 0.5 * at->normal.y, 0.5 + 0.5 * at->normal.z);
    }
}

// Stage 1 as a picture: a pixel for each vertex in the view.
static image draw_points(const frame *drawn, const scene *world) {
    image picture = create_image(drawn->width, drawn->height);
    int count = 0;
    for (int i = 0; i < world->object_count; i++) {
        count += world->meshes[world->objects[i].mesh].position_count;
    }
    for (int i = 0; i < count; i++) {
        vec4 at = drawn->clip[i];
        bool seen = true;
        for (int plane = 0; plane < PLANES; plane++) {
            seen = seen && inside(at, plane, 1) > 0;
        }
        if (seen) {
            int x = (int)((at.x / at.w + 1) / 2 * drawn->width),
                y = (int)((1 - at.y / at.w) / 2 * drawn->height);
            x = x < drawn->width ? x : drawn->width - 1;
            y = y < drawn->height ? y : drawn->height - 1;
            picture.pixels[(size_t)y * (size_t)drawn->width + (size_t)x] = (vec3){1, 1, 1};
        }
    }
    return picture;
}

// Stage 4: the colour of each pixel, once, for the triangle in front.
image shade(const frame *drawn, const scene *world, const settings *how) {
    if (how->show == SHOW_POINTS) {
        return draw_points(drawn, world);
    }
    image picture = create_image(drawn->width, drawn->height);
    size_t pixels = (size_t)drawn->width * (size_t)drawn->height;
    double nearest = HUGE_VAL, farthest = -HUGE_VAL;
    for (size_t i = 0; i < pixels; i++) {
        if (drawn->front[i] >= 0) {
            nearest = fmin(nearest, drawn->depths[i]);
            farthest = fmax(farthest, drawn->depths[i]);
        }
    }
    bool is_light = how->show == SHOW_PICTURE || how->show >= SHOW_AMBIENT;
    vec3 *pixel = picture.pixels;
    for (int y = 0; y < drawn->height; y++) {
        for (int x = 0; x < drawn->width; x++, pixel++) {
            fragment at;
            if (!fragment_at(drawn, world, how, x, y, &at)) {
                *pixel = how->show == SHOW_PICTURE     ? world->background
                         : how->show == SHOW_WIREFRAME ? (vec3){1, 1, 1}
                                                       : (vec3){0, 0, 0};
            } else if (is_light) {
                *pixel = lit(drawn, world, how, &at);
            } else {
                *pixel =
                    stage_color(drawn, &at, how->show, (size_t)(pixel - picture.pixels), nearest, farthest);
            }
        }
    }
    return picture;
}

image render(const scene *world, const settings *how, pipeline_counts *counts) {
    frame drawn = create_frame(how->width, how->height);
    transform_vertices(&drawn, world);
    assemble_triangles(&drawn, world, how->keep_back_faces);
    rasterise(&drawn);
    image picture = shade(&drawn, world, how);
    if (counts != NULL) {
        *counts = drawn.counts;
    }
    free_frame(&drawn);
    return picture;
}
