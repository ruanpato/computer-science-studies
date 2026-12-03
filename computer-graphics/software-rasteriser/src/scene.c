#include "scene.h"

#include <stdlib.h>
#include <string.h>

#include "image.h"
#include "obj.h"

enum { MAX_DEPTH = 16 }; // groups inside groups, and files that include files

// What the reader knows besides the scene itself.
typedef struct {
    scene *world;
    error *problem;
    mat4 frames[MAX_DEPTH + 1]; // the frame of each open group
    int depth;
    int files;
    vec3 shine;
    int exponent;
} reader;

// What can follow the sizes of a shape.
typedef struct {
    vec3 at, turn, stretch;
    int material, around, down;
    double repeat;
} options;

bool read_color(const char *word, vec3 *color) {
    if (word[0] != '#' || strlen(word) != 7 || strspn(word + 1, "0123456789abcdefABCDEF") != 6) {
        return false;
    }
    unsigned long value = strtoul(word + 1, NULL, 16);
    color->x = linear_from_srgb((double)(value >> 16) / 255);
    color->y = linear_from_srgb((double)(value >> 8 & 255) / 255);
    color->z = linear_from_srgb((double)(value & 255) / 255);
    return true;
}

void orbit_camera(scene *world, double degrees) {
    mat4 turned = rotation((vec3){0, degrees, 0});
    world->eye = add(world->target, transform_direction(&turned, subtract(world->eye, world->target)));
}

int find_material(const scene *world, const char *name) {
    for (int i = 0; i < world->material_count; i++) {
        if (strcmp(world->materials[i].name, name) == 0) {
            return i;
        }
    }
    return -1;
}

int find_texture(const scene *world, const char *name) {
    for (int i = 0; i < world->texture_count; i++) {
        if (strcmp(world->textures[i].name, name) == 0) {
            return i;
        }
    }
    return -1;
}

int add_material(scene *world, const char *name, vec3 color) {
    world->materials = with_room(world->materials, world->material_count, sizeof(material));
    material *added = &world->materials[world->material_count];
    snprintf(added->name, sizeof added->name, "%s", name);
    added->color = color;
    added->texture = -1;
    added->exponent = 1;
    return world->material_count++;
}

vec3 texture_color(const texture *picture, double u, double v) {
    int x = (int)((u - floor(u)) * picture->width), y = (int)((v - floor(v)) * picture->height);
    x = x < picture->width ? x : picture->width - 1;
    y = y < picture->height ? y : picture->height - 1;
    return picture->texels[(picture->height - 1 - y) * picture->width + x];
}

// Reads `count` numbers from the word `at` on.
static bool read_numbers(const lines *in, error *problem, int at, int count, double *values) {
    for (int i = 0; i < count; i++) {
        if (at + i >= in->count) {
            return fail_line(in, problem, "`%s` needs %d numbers", in->words[at - 1], count);
        }
        if (!read_number(in->words[at + i], &values[i])) {
            return fail_line(in, problem, "%.40s is not a number", in->words[at + i]);
        }
    }
    return true;
}

static bool read_vector(const lines *in, error *problem, int at, vec3 *vector) {
    double values[3];
    if (!read_numbers(in, problem, at, 3, values)) {
        return false;
    }
    *vector = (vec3){values[0], values[1], values[2]};
    return true;
}

static bool read_color_at(const lines *in, error *problem, int at, vec3 *color) {
    if (at >= in->count) {
        return fail_line(in, problem, "a colour such as #ff8800 is missing");
    }
    return read_color(in->words[at], color) ||
           fail_line(in, problem, "%.40s is not a colour such as #ff8800", in->words[at]);
}

// A colour and a strength that is not negative: their product.
static bool read_light(const lines *in, error *problem, int at, vec3 *color) {
    double strength;
    if (!read_color_at(in, problem, at, color) || !read_numbers(in, problem, at + 1, 1, &strength)) {
        return false;
    }
    if (strength < 0) {
        return fail_line(in, problem, "the strength of a light cannot be negative");
    }
    *color = scale(*color, strength);
    return true;
}

static bool read_shine(const lines *in, error *problem, int at, vec3 *shine, int *exponent) {
    if (!read_color_at(in, problem, at, shine)) {
        return false;
    }
    return (at + 1 < in->count && read_integer(in->words[at + 1], 1, 10000, exponent)) ||
           fail_line(in, problem, "`shine` needs a colour and an exponent from 1 to 10000");
}

// Whether the line has exactly this many words.
static bool has_words(const lines *in, error *problem, int count) {
    return in->count == count || fail_line(in, problem, "`%.40s` takes %d values, and here it has %d",
                                           in->words[0], count - 1, in->count - 1);
}

// A name that is new in its list.
static bool read_new_name(const lines *in, error *problem, bool taken) {
    if (in->count < 2) {
        return fail_line(in, problem, "`%s` needs a name", in->words[0]);
    }
    if (strlen(in->words[1]) >= NAME_LENGTH) {
        return fail_line(in, problem, "a name has at most %d characters", NAME_LENGTH - 1);
    }
    return !taken || fail_line(in, problem, "there is already a %s named %s", in->words[0], in->words[1]);
}

static bool read_material(reader *state, const lines *in) {
    scene *world = state->world;
    vec3 color;
    if (!read_new_name(in, state->problem, in->count > 1 && find_material(world, in->words[1]) >= 0) ||
        !read_color_at(in, state->problem, 2, &color)) {
        return false;
    }
    int number = add_material(world, in->words[1], color); // it can move the list
    material *added = &world->materials[number];
    for (int at = 3; at < in->count;) {
        if (strcmp(in->words[at], "shine") == 0) {
            if (!read_shine(in, state->problem, at + 1, &added->shine, &added->exponent)) {
                return false;
            }
            at += 3;
        } else if (strcmp(in->words[at], "texture") == 0) {
            added->texture = at + 1 < in->count ? find_texture(world, in->words[at + 1]) : -1;
            if (added->texture < 0 || world->textures[added->texture].height == 0) {
                return fail_line(in, state->problem,
                                 "`texture` needs the name of a texture that is above, with its rows");
            }
            at += 2;
        } else if (strcmp(in->words[at], "mirror") == 0) {
            if (!read_numbers(in, state->problem, at + 1, 1, &added->mirror)) {
                return false;
            }
            if (added->mirror < 0 || added->mirror > 1) {
                return fail_line(in, state->problem, "`mirror` needs a share from 0 to 1");
            }
            at += 2;
        } else if (strcmp(in->words[at], "glass") == 0) {
            if (!read_numbers(in, state->problem, at + 1, 1, &added->glass)) {
                return false;
            }
            if (added->glass < 1 || added->glass > 4) {
                return fail_line(in, state->problem, "`glass` needs an index of refraction from 1 to 4");
            }
            at += 2;
        } else {
            return fail_line(in, state->problem, "a material has no `%.40s`", in->words[at]);
        }
    }
    return true;
}

static bool read_texture(reader *state, const lines *in) {
    scene *world = state->world;
    if (!read_new_name(in, state->problem, in->count > 1 && find_texture(world, in->words[1]) >= 0) ||
        !has_words(in, state->problem, 2)) {
        return false;
    }
    world->textures = with_room(world->textures, world->texture_count, sizeof(texture));
    snprintf(world->textures[world->texture_count++].name, NAME_LENGTH, "%s", in->words[1]);
    return true;
}

static bool read_pixel(reader *state, const lines *in) {
    if (state->world->texture_count == 0) {
        return fail_line(in, state->problem, "`%s` comes after a `texture`", in->words[0]);
    }
    texture *picture = &state->world->textures[state->world->texture_count - 1];
    vec3 color;
    if (!has_words(in, state->problem, 3) || !read_color_at(in, state->problem, 2, &color)) {
        return false;
    }
    unsigned char name = (unsigned char)in->words[1][0];
    if (strlen(in->words[1]) != 1 || name >= 128) {
        return fail_line(in, state->problem, "`pixel` needs one ASCII character and its colour");
    }
    picture->palette[name] = color;
    picture->known[name] = true;
    return true;
}

static bool read_row(reader *state, const lines *in) {
    if (state->world->texture_count == 0) {
        return fail_line(in, state->problem, "`%s` comes after a `texture`", in->words[0]);
    }
    texture *picture = &state->world->textures[state->world->texture_count - 1];
    if (!has_words(in, state->problem, 2)) {
        return false;
    }
    int width = (int)strlen(in->words[1]);
    if (picture->height > 0 && width != picture->width) {
        return fail_line(in, state->problem, "this row has %d pixels, and the one above has %d", width,
                         picture->width);
    }
    picture->width = width;
    for (int x = 0; x < width; x++) {
        unsigned char name = (unsigned char)in->words[1][x];
        if (name >= 128 || !picture->known[name]) {
            return fail_line(in, state->problem,
                             "the character at the place %d of the row has no `pixel` above", x + 1);
        }
        picture->texels = with_room(picture->texels, picture->height * width + x, sizeof(vec3));
        picture->texels[picture->height * width + x] = picture->palette[name];
    }
    picture->height++;
    return true;
}

static bool read_light_line(reader *state, const lines *in) {
    light added = {.far_away = strcmp(in->words[0], "sun") == 0};
    if (!has_words(in, state->problem, 6) || !read_vector(in, state->problem, 1, &added.at) ||
        !read_light(in, state->problem, 4, &added.color)) {
        return false;
    }
    if (added.far_away) {
        if (length(added.at) == 0) {
            return fail_line(in, state->problem, "the sun needs a direction that is not 0 0 0");
        }
        added.at = normalize(added.at);
    }
    scene *world = state->world;
    world->lights = with_room(world->lights, world->light_count, sizeof(light));
    world->lights[world->light_count++] = added;
    return true;
}

static bool read_ambient(reader *state, const lines *in) {
    scene *world = state->world;
    double strength;
    if (!has_words(in, state->problem, 4) || !read_color_at(in, state->problem, 1, &world->sky) ||
        !read_light(in, state->problem, 2, &world->ground) ||
        !read_numbers(in, state->problem, 3, 1, &strength)) {
        return false;
    }
    world->sky = scale(world->sky, strength);
    return true;
}

static bool read_camera(reader *state, const lines *in) {
    scene *world = state->world;
    if (!has_words(in, state->problem, 8) || !read_vector(in, state->problem, 1, &world->eye) ||
        !read_vector(in, state->problem, 4, &world->target) ||
        !read_numbers(in, state->problem, 7, 1, &world->angle)) {
        return false;
    }
    vec3 ahead = subtract(world->target, world->eye);
    if (ahead.x == 0 && ahead.z == 0) {
        return fail_line(in, state->problem,
                         "the camera cannot look straight up, straight down or at itself");
    }
    return (world->angle >= 1 && world->angle <= 170) ||
           fail_line(in, state->problem, "the angle of the camera goes from 1 to 170 degrees");
}

static bool read_clip(reader *state, const lines *in) {
    double distances[2];
    if (!has_words(in, state->problem, 3) || !read_numbers(in, state->problem, 1, 2, distances)) {
        return false;
    }
    state->world->near = distances[0];
    state->world->far = distances[1];
    return (distances[0] >= 1e-3 && distances[0] < distances[1]) ||
           fail_line(in, state->problem,
                     "`clip` needs a near distance of at least 0.001 and a larger far one");
}

// The material of a colour, with the highlight of the last `shine`.
static int colored_material(reader *state, const char *word, vec3 color) {
    char name[NAME_LENGTH];
    snprintf(name, sizeof name, "%s/%d/%.4f/%.4f/%.4f", word, state->exponent, state->shine.x, state->shine.y,
             state->shine.z);
    int known = find_material(state->world, name);
    if (known >= 0) {
        return known;
    }
    int number = add_material(state->world, name, color);
    state->world->materials[number].shine = state->shine;
    state->world->materials[number].exponent = state->exponent;
    return number;
}

// The options of a shape or of a group, from the word `at` to the end of the line.
static bool read_options(reader *state, const lines *in, int at, options *chosen) {
    error *problem = state->problem;
    *chosen = (options){.stretch = {1, 1, 1}, .material = -1, .around = 24, .down = 16, .repeat = 1};
    while (at < in->count) {
        const char *word = in->words[at++];
        const char *value = at < in->count ? in->words[at] : "";
        if (strcmp(word, "at") == 0 || strcmp(word, "turn") == 0 || strcmp(word, "stretch") == 0) {
            vec3 *vector = word[0] == 'a' ? &chosen->at : word[0] == 't' ? &chosen->turn : &chosen->stretch;
            if (!read_vector(in, problem, at, vector)) {
                return false;
            }
            at += 3;
        } else if (strcmp(word, "color") == 0) {
            vec3 color;
            if (!read_color_at(in, problem, at++, &color)) {
                return false;
            }
            chosen->material = colored_material(state, value, color);
        } else if (strcmp(word, "material") == 0) {
            chosen->material = find_material(state->world, value);
            if (chosen->material < 0) {
                return fail_line(in, problem, "there is no material named \"%.40s\" above", value);
            }
            at++;
        } else if (strcmp(word, "detail") == 0) {
            if (!read_integer(value, 3, 512, &chosen->around)) {
                return fail_line(in, problem, "`detail` needs a number of faces from 3 to 512");
            }
            at++;
            if (at < in->count && read_integer(in->words[at], 2, 512, &chosen->down)) {
                at++;
            }
        } else if (strcmp(word, "repeat") == 0) {
            if (!read_number(value, &chosen->repeat) || chosen->repeat <= 0) {
                return fail_line(in, problem, "`repeat` needs a positive number");
            }
            at++;
        } else {
            return fail_line(in, problem,
                             "`%.40s` is not at, turn, stretch, color, material, detail or repeat", word);
        }
    }
    return (chosen->stretch.x > 0 && chosen->stretch.y > 0 && chosen->stretch.z > 0) ||
           fail_line(in, problem, "`stretch` needs positive numbers");
}

// The matrix that places something in the frame of the open group: stretched, then turned, then moved.
static mat4 placed(const reader *state, const options *chosen) {
    mat4 moved = translation(chosen->at), turned = rotation(chosen->turn),
         stretched = scaling(chosen->stretch);
    mat4 turned_shape = matrix_product(&turned, &stretched);
    mat4 local = matrix_product(&moved, &turned_shape);
    return matrix_product(&state->frames[state->depth], &local);
}

// The new object stands for its triangles.
static object *add_object(scene *world, mat4 model, mesh shape) {
    world->meshes = with_room(world->meshes, world->mesh_count, sizeof(mesh));
    world->meshes[world->mesh_count] = shape;
    world->objects = with_room(world->objects, world->object_count, sizeof(object));
    object *added = &world->objects[world->object_count++];
    *added = (object){.model = model, .mesh = world->mesh_count++, .kind = MESH_OBJECT, .material = -1};
    return added;
}

static bool read_shape(reader *state, const lines *in, int sizes) {
    error *problem = state->problem;
    const char *kind = in->words[0];
    double size[3] = {1, 1, 1};
    options chosen;
    if (!read_numbers(in, problem, 1, sizes, size) || !read_options(state, in, 1 + sizes, &chosen)) {
        return false;
    }
    // A cylinder can end in a point, above or below.
    bool cone =
        strcmp(kind, "cylinder") == 0 && size[0] >= 0 && size[1] >= 0 && size[0] + size[1] > 0 && size[2] > 0;
    if (!cone && (size[0] <= 0 || size[1] <= 0 || size[2] <= 0)) {
        return fail_line(in, problem, "the sizes of a %s are positive", kind);
    }
    if (chosen.material < 0) {
        return fail_line(in, problem, "a %s needs `color` or `material`", kind);
    }
    mat4 model = placed(state, &chosen), inverse;
    if (!invert_affine(&model, &inverse)) {
        return fail_line(in, problem, "the shape is too small or too large to be drawn");
    }
    object *added = add_object(
        state->world, model,
        strcmp(kind, "box") == 0 ? box_mesh((vec3){size[0], size[1], size[2]}, chosen.material)
        : strcmp(kind, "cylinder") == 0
            ? cylinder_mesh(size[0], size[1], size[2], chosen.around, chosen.material)
        : strcmp(kind, "sphere") == 0 ? sphere_mesh(size[0], chosen.around, chosen.down, chosen.material)
                                      : plane_mesh(size[0], size[1], chosen.repeat, chosen.material));
    if (strcmp(kind, "sphere") == 0 || strcmp(kind, "plane") == 0) {
        added->kind = kind[0] == 's' ? SPHERE_OBJECT : PLANE_OBJECT;
        added->size[0] = size[0];
        added->size[1] = size[1];
        added->repeat = chosen.repeat;
        added->material = chosen.material;
    }
    return true;
}

static bool read_mesh(reader *state, const lines *in) {
    char path[LINE_LENGTH];
    options chosen;
    if (in->count < 2) {
        return fail_line(in, state->problem, "`mesh` needs the name of an OBJ file");
    }
    if (!read_options(state, in, 2, &chosen)) {
        return false;
    }
    if (!path_beside(in->path, in->words[1], path, sizeof path)) {
        return fail_line(in, state->problem, "the name of the file is too long");
    }
    mat4 model = placed(state, &chosen), inverse;
    if (!invert_affine(&model, &inverse)) {
        return fail_line(in, state->problem, "the mesh is too small or too large to be drawn");
    }
    mesh shape;
    if (!load_obj(path, state->world, chosen.material, &shape, state->problem)) {
        return false;
    }
    add_object(state->world, model, shape);
    return true;
}

static bool read_group(reader *state, const lines *in) {
    options chosen;
    if (!read_options(state, in, 1, &chosen)) {
        return false;
    }
    if (state->depth == MAX_DEPTH) {
        return fail_line(in, state->problem, "there are more than %d groups inside each other", MAX_DEPTH);
    }
    mat4 frame = placed(state, &chosen);
    state->frames[++state->depth] = frame;
    return true;
}

static bool read_file(reader *state, const char *path);

static bool read_include(reader *state, const lines *in) {
    char path[LINE_LENGTH];
    if (!has_words(in, state->problem, 2)) {
        return false;
    }
    if (state->files == MAX_DEPTH) {
        return fail_line(in, state->problem, "there are more than %d files that include each other",
                         MAX_DEPTH);
    }
    if (!path_beside(in->path, in->words[1], path, sizeof path)) {
        return fail_line(in, state->problem, "the name of the file is too long");
    }
    return read_file(state, path);
}

static bool read_line(reader *state, const lines *in) {
    const char *word = in->words[0];
    scene *world = state->world;
    if (strcmp(word, "camera") == 0) {
        return read_camera(state, in);
    }
    if (strcmp(word, "clip") == 0) {
        return read_clip(state, in);
    }
    if (strcmp(word, "background") == 0) {
        return has_words(in, state->problem, 2) && read_color_at(in, state->problem, 1, &world->background);
    }
    if (strcmp(word, "ambient") == 0) {
        return read_ambient(state, in);
    }
    if (strcmp(word, "sun") == 0 || strcmp(word, "lamp") == 0) {
        return read_light_line(state, in);
    }
    if (strcmp(word, "texture") == 0) {
        return read_texture(state, in);
    }
    if (strcmp(word, "pixel") == 0) {
        return read_pixel(state, in);
    }
    if (strcmp(word, "row") == 0) {
        return read_row(state, in);
    }
    if (strcmp(word, "material") == 0) {
        return read_material(state, in);
    }
    if (strcmp(word, "shine") == 0) {
        return has_words(in, state->problem, 3) &&
               read_shine(in, state->problem, 1, &state->shine, &state->exponent);
    }
    if (strcmp(word, "box") == 0 || strcmp(word, "cylinder") == 0) {
        return read_shape(state, in, 3);
    }
    if (strcmp(word, "sphere") == 0) {
        return read_shape(state, in, 1);
    }
    if (strcmp(word, "plane") == 0) {
        return read_shape(state, in, 2);
    }
    if (strcmp(word, "mesh") == 0) {
        return read_mesh(state, in);
    }
    if (strcmp(word, "group") == 0) {
        return read_group(state, in);
    }
    if (strcmp(word, "include") == 0) {
        return read_include(state, in);
    }
    return fail_line(in, state->problem, "`%.40s` is not a word of the scene format", word);
}

static bool read_file(reader *state, const char *path) {
    // The lines are in the heap because files include files, and the stack of Windows is small.
    lines *in = allocate(1, sizeof *in);
    bool read = open_lines(in, path, state->problem);
    if (read) {
        int outside = state->depth, found;
        state->files++;
        while (read && (found = next_line(in, state->problem)) != 0) {
            if (found < 0) {
                read = false;
            } else if (strcmp(in->words[0], "end") != 0) {
                read = read_line(state, in);
            } else if (state->depth == outside) {
                read = fail_line(in, state->problem, "`end` without a `group` in this file");
            } else {
                state->depth--;
            }
        }
        if (read && state->depth != outside) {
            read = fail(state->problem, "%s: a `group` has no `end`", path);
        }
        state->files--;
        close_lines(in);
    }
    free(in);
    return read;
}

// The camera and the lights for an OBJ file on its own: they look at the middle of it from above and from one
// side.
static bool show_mesh(scene *world, const char *path, error *problem) {
    mesh shape;
    if (!load_obj(path, world, -1, &shape, problem)) {
        return false;
    }
    add_object(world, identity(), shape);
    vec3 least = shape.positions[0], most = least;
    for (int i = 0; i < shape.position_count; i++) {
        vec3 at = shape.positions[i];
        least = (vec3){fmin(least.x, at.x), fmin(least.y, at.y), fmin(least.z, at.z)};
        most = (vec3){fmax(most.x, at.x), fmax(most.y, at.y), fmax(most.z, at.z)};
    }
    double radius = length(subtract(most, least)) / 2;
    if (!(radius >= 1e-6 && radius <= 1e6)) {
        return fail(problem, "%s: the mesh is too small or too large to be seen", path);
    }
    world->target = scale(add(least, most), 0.5);
    world->eye = add(world->target, scale(normalize((vec3){3, 2, 5}), 3 * radius));
    world->near = radius;
    world->far = 5 * radius;
    world->lights = with_room(world->lights, world->light_count, sizeof(light));
    world->lights[world->light_count++] = (light){true, normalize((vec3){1, 4, 3}), {0.8, 0.8, 0.8}};
    return true;
}

bool load_scene(scene *world, const char *path, error *problem) {
    *world = (scene){.eye = {0, 0, 5},
                     .angle = 45,
                     .near = 0.1,
                     .far = 200,
                     .sky = {0.3, 0.3, 0.3},
                     .ground = {0.2, 0.2, 0.2}};
    reader state = {.world = world, .problem = problem, .exponent = 1};
    state.frames[0] = identity();
    size_t size = strlen(path);
    bool is_scene = size >= 6 && strcmp(path + size - 6, ".scene") == 0;
    bool loaded = is_scene ? read_file(&state, path) : show_mesh(world, path, problem);
    if (loaded && world->object_count == 0) {
        loaded = fail(problem, "%s: there is nothing to draw in it", path);
    }
    if (!loaded) {
        free_scene(world);
    }
    return loaded;
}

void free_scene(scene *world) {
    for (int i = 0; i < world->texture_count; i++) {
        free(world->textures[i].texels);
    }
    for (int i = 0; i < world->mesh_count; i++) {
        free_mesh(&world->meshes[i]);
    }
    free(world->lights);
    free(world->materials);
    free(world->textures);
    free(world->meshes);
    free(world->objects);
    *world = (scene){0};
}
