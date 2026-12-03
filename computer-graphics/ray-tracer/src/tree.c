#include "tree.h"

#include <stdlib.h>

#include "support.h"

// A leaf has a few pieces, and a node is split where the cost of its children, by the surface of their boxes,
// is the least among the borders of BINS slices along each axis. Deep down the pieces are split in half, so
// that the depth has a limit.
enum { LEAF = 4, BINS = 16, DEEP = 40, MAX_TREE_DEPTH = 80 };

static const box EMPTY = {{HUGE_VAL, HUGE_VAL, HUGE_VAL}, {-HUGE_VAL, -HUGE_VAL, -HUGE_VAL}};

static double lesser(double a, double b) {
    return a < b ? a : b;
}

static double greater(double a, double b) {
    return a > b ? a : b;
}

static box join(const box *a, const box *b) {
    return (box){
        {lesser(a->least.x, b->least.x), lesser(a->least.y, b->least.y), lesser(a->least.z, b->least.z)},
        {greater(a->most.x, b->most.x), greater(a->most.y, b->most.y), greater(a->most.z, b->most.z)}};
}

static void include(box *around, vec3 point) {
    box alone = {point, point};
    *around = join(around, &alone);
}

// Half of the surface of a box; 0 for an empty one.
static double surface_of(const box *around) {
    vec3 size = subtract(around->most, around->least);
    return size.x < 0 ? 0 : size.x * size.y + size.y * size.z + size.z * size.x;
}

static double along(vec3 vector, int axis) {
    return axis == 0 ? vector.x : axis == 1 ? vector.y : vector.z;
}

static vec3 middle_of(const box *around) {
    return scale(add(around->least, around->most), 0.5);
}

// A little room around a box, so that the rounding in `hit_box` never loses what is on its sides.
static box with_margin(box around) {
    double size = greater(length(around.least), length(around.most));
    vec3 margin = scale((vec3){1, 1, 1}, 1e-9 * (1 + size));
    return (box){subtract(around.least, margin), add(around.most, margin)};
}

static box box_of(const scene *world, const piece *one) {
    box around = EMPTY;
    const object *of = &world->objects[one->object];
    if (one->triangle >= 0) {
        for (int i = 0; i < 3; i++) {
            include(&around, one->corners[i]);
        }
    } else if (of->kind == PLANE_OBJECT) {
        for (int i = 0; i < 4; i++) {
            vec3 corner = {(i & 1 ? 0.5 : -0.5) * of->size[0], 0, (i & 2 ? 0.5 : -0.5) * of->size[1]};
            include(&around, transform_point(&of->model, corner));
        }
    } else {
        // A stretched and turned sphere is as wide as the length of a row of its matrix.
        vec3 middle = transform_point(&of->model, (vec3){0, 0, 0});
        double reach[3];
        for (int i = 0; i < 3; i++) {
            const double *row = of->model.at[i];
            reach[i] = of->size[0] * sqrt(row[0] * row[0] + row[1] * row[1] + row[2] * row[2]);
        }
        vec3 size = {reach[0], reach[1], reach[2]};
        around = (box){subtract(middle, size), add(middle, size)};
    }
    return with_margin(around);
}

typedef struct {
    tree *shapes;
    box *boxes; // of each piece, in the order of the pieces
} builder;

static void swap(builder *work, int i, int j) {
    piece one = work->shapes->pieces[i];
    work->shapes->pieces[i] = work->shapes->pieces[j];
    work->shapes->pieces[j] = one;
    box around = work->boxes[i];
    work->boxes[i] = work->boxes[j];
    work->boxes[j] = around;
}

static int bin_of(double place, double least, double most) {
    int bin = (int)(BINS * (place - least) / (most - least));
    return bin < BINS ? bin : BINS - 1;
}

// Puts the pieces of the first child before the ones of the second, and returns where the second begins.
// `first` means that they are better together, in a leaf.
static int split(builder *work, int first, int count, const box *around, int depth) {
    if (depth >= DEEP) {
        return count <= LEAF ? first : first + count / 2;
    }
    box middles = EMPTY;
    for (int i = first; i < first + count; i++) {
        include(&middles, middle_of(&work->boxes[i]));
    }
    // To ask one shape costs about as much as to ask one box. A split costs its two boxes.
    double best = count <= LEAF ? count * surface_of(around) : HUGE_VAL;
    int best_axis = -1, best_bin = 0;
    for (int axis = 0; axis < 3; axis++) {
        double least = along(middles.least, axis), most = along(middles.most, axis);
        if (!(least < most)) {
            continue;
        }
        box boxes[BINS];
        int counts[BINS] = {0};
        for (int bin = 0; bin < BINS; bin++) {
            boxes[bin] = EMPTY;
        }
        for (int i = first; i < first + count; i++) {
            int bin = bin_of(along(middle_of(&work->boxes[i]), axis), least, most);
            boxes[bin] = join(&boxes[bin], &work->boxes[i]);
            counts[bin]++;
        }
        double after[BINS]; // the cost of the slices from each one to the last
        box side = EMPTY;
        int pieces = 0;
        for (int bin = BINS - 1; bin > 0; bin--) {
            side = join(&side, &boxes[bin]);
            pieces += counts[bin];
            after[bin] = pieces * surface_of(&side);
        }
        side = EMPTY;
        pieces = 0;
        for (int bin = 1; bin < BINS; bin++) {
            side = join(&side, &boxes[bin - 1]);
            pieces += counts[bin - 1];
            double cost = 2 * surface_of(around) + pieces * surface_of(&side) + after[bin];
            if (pieces > 0 && pieces < count && cost < best) {
                best = cost;
                best_axis = axis;
                best_bin = bin;
            }
        }
    }
    if (best_axis < 0) {
        return count <= LEAF ? first : first + count / 2; // all of them have the same middle
    }
    double least = along(middles.least, best_axis), most = along(middles.most, best_axis);
    int second = first;
    for (int i = first; i < first + count; i++) {
        if (bin_of(along(middle_of(&work->boxes[i]), best_axis), least, most) < best_bin) {
            swap(work, i, second++);
        }
    }
    return second;
}

static void build_node(builder *work, int first, int count, int depth) {
    tree *shapes = work->shapes;
    int number = shapes->node_count++;
    node *made = &shapes->nodes[number];
    shapes->depth = depth > shapes->depth ? depth : shapes->depth;
    made->around = EMPTY;
    for (int i = first; i < first + count; i++) {
        made->around = join(&made->around, &work->boxes[i]);
    }
    int second = count == 1 ? first : split(work, first, count, &made->around, depth);
    if (second == first) {
        made->first = first;
        made->count = count;
        return;
    }
    build_node(work, first, second - first, depth + 1);
    made->first = shapes->node_count;
    build_node(work, second, first + count - second, depth + 1);
}

static bool is_exact(const scene *world, const object *of, bool triangles) {
    return !triangles && (of->kind == PLANE_OBJECT ||
                          (of->kind == SPHERE_OBJECT && world->materials[of->material].texture < 0));
}

static void add_piece(tree *shapes, piece added) {
    shapes->has_glass = shapes->has_glass || shapes->world->materials[added.material].glass > 0;
    shapes->pieces[shapes->piece_count++] = added;
}

tree build_tree(const scene *world, bool triangles) {
    tree shapes = {.world = world};
    size_t most = 0;
    for (int i = 0; i < world->object_count; i++) {
        const object *of = &world->objects[i];
        most += is_exact(world, of, triangles) ? 1 : (size_t)world->meshes[of->mesh].triangle_count;
    }
    shapes.pieces = allocate(most, sizeof(piece));
    shapes.nodes = allocate(2 * most, sizeof(node));
    shapes.inverses = allocate((size_t)world->object_count, sizeof(mat4));
    for (int i = 0; i < world->object_count; i++) {
        const object *of = &world->objects[i];
        const mesh *shape = &world->meshes[of->mesh];
        invert_affine(&of->model, &shapes.inverses[i]); // the reader of the scene refuses what has no inverse
        if (is_exact(world, of, triangles)) {
            add_piece(&shapes, (piece){.object = i, .triangle = -1, .material = of->material});
            continue;
        }
        for (int j = 0; j < shape->triangle_count; j++) {
            const triangle *corners = &shape->triangles[j];
            piece added = {.object = i, .triangle = j, .material = corners->material};
            for (int k = 0; k < 3; k++) {
                added.corners[k] = transform_point(&of->model, shape->positions[corners->position[k]]);
            }
            add_piece(&shapes, added);
        }
    }
    if (shapes.piece_count > 0) {
        builder work = {&shapes, allocate((size_t)shapes.piece_count, sizeof(box))};
        for (int i = 0; i < shapes.piece_count; i++) {
            work.boxes[i] = box_of(world, &shapes.pieces[i]);
        }
        build_node(&work, 0, shapes.piece_count, 0);
        free(work.boxes);
    }
    return shapes;
}

void free_tree(tree *shapes) {
    free(shapes->pieces);
    free(shapes->nodes);
    free(shapes->inverses);
    *shapes = (tree){0};
}

bool hit_piece(const tree *shapes, const piece *one, const ray *way, double least, double most, hit *found) {
    double t;
    if (one->triangle >= 0) {
        vec3 weights;
        if (!hit_triangle(way, one->corners, &t, &weights) || !(t > least && t < most)) {
            return false;
        }
        *found = (hit){t, one, weights};
        return true;
    }
    // The inverse matrix keeps t, because the direction goes through it too and keeps the length that it
    // gets.
    const object *of = &shapes->world->objects[one->object];
    const mat4 *inverse = &shapes->inverses[one->object];
    ray local = {transform_point(inverse, way->origin), transform_direction(inverse, way->direction)};
    if (of->kind == SPHERE_OBJECT) {
        double both[2];
        if (!hit_sphere(&local, of->size[0], both)) {
            return false;
        }
        t = both[0] > least ? both[0] : both[1];
    } else {
        if (!hit_plane(&local, &t)) {
            return false;
        }
        vec3 at = point_on(&local, t);
        if (!(fabs(at.x) <= of->size[0] / 2 && fabs(at.z) <= of->size[1] / 2)) {
            return false;
        }
    }
    if (!(t > least && t < most)) {
        return false;
    }
    *found = (hit){.t = t, .of = one};
    return true;
}

static bool matters(const tree *shapes, const piece *one, shape_choice which) {
    return which == ALL_SHAPES ||
           (shapes->world->materials[one->material].glass > 0) == (which == GLASS_SHAPES);
}

// Goes down the tree, into the nearer of two children first. What is found makes `most` smaller, and then
// whole branches are behind it. With `any` the first thing that is found ends the search.
static bool search(const tree *shapes, const ray *way, double least, double most, shape_choice which,
                   bool any, hit *found, ray_counts *counts) {
    struct {
        int number;
        double enter;
    } waiting[MAX_TREE_DEPTH];
    int depth = 0;
    bool met = false;
    vec3 inverse = inverse_direction(way->direction);
    if (shapes->node_count == 0) {
        return false;
    }
    counts->boxes++;
    int number = 0;
    double enter = hit_box(&shapes->nodes[0].around, way->origin, inverse, least, most);
    while (true) {
        if (enter < most) {
            const node *at = &shapes->nodes[number];
            if (at->count == 0) {
                counts->boxes += 2;
                int one = number + 1, other = at->first;
                double enter_one = hit_box(&shapes->nodes[one].around, way->origin, inverse, least, most),
                       enter_other = hit_box(&shapes->nodes[other].around, way->origin, inverse, least, most);
                bool swapped = enter_other < enter_one;
                waiting[depth].number = swapped ? one : other;
                waiting[depth++].enter = swapped ? enter_one : enter_other;
                number = swapped ? other : one;
                enter = swapped ? enter_other : enter_one;
                continue;
            }
            for (int i = at->first; i < at->first + at->count; i++) {
                const piece *one = &shapes->pieces[i];
                if (!matters(shapes, one, which)) {
                    continue;
                }
                counts->shapes++;
                if (hit_piece(shapes, one, way, least, most, found)) {
                    if (any) {
                        return true;
                    }
                    most = found->t;
                    met = true;
                }
            }
        }
        if (depth == 0) {
            return met;
        }
        number = waiting[--depth].number;
        enter = waiting[depth].enter;
    }
}

bool find_first(const tree *shapes, const ray *way, double least, double most, shape_choice which, hit *found,
                ray_counts *counts) {
    return search(shapes, way, least, most, which, false, found, counts);
}

bool is_blocked(const tree *shapes, const ray *way, double least, double most, ray_counts *counts) {
    hit ignored;
    return search(shapes, way, least, most, OPAQUE_SHAPES, true, &ignored, counts);
}
