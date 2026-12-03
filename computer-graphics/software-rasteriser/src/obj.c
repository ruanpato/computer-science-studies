#include "obj.h"

#include <stdlib.h>
#include <string.h>

#include "image.h"
#include "numbers.h"

// Reads the numbers of a line, from `least` to `most` of them. The ones that are missing stay as they are.
static bool read_values(const lines *in, int least, int most, double *values, error *problem) {
    if (in->count - 1 < least) {
        return fail_line(in, problem, "`%s` needs %d numbers, and here it has %d", in->words[0], least,
                         in->count - 1);
    }
    for (int i = 0; i < most && i + 1 < in->count; i++) {
        if (!read_number(in->words[i + 1], &values[i])) {
            return fail_line(in, problem, "%.40s is not a number", in->words[i + 1]);
        }
    }
    return true;
}

// The name that follows `newmtl` or `usemtl`.
static bool read_name(const lines *in, error *problem) {
    if (in->count != 2) {
        return fail_line(in, problem, "`%s` needs one name, without spaces", in->words[0]);
    }
    return strlen(in->words[1]) < NAME_LENGTH ||
           fail_line(in, problem, "a name has at most %d characters", NAME_LENGTH - 1);
}

static bool read_material_line(const lines *in, scene *world, int *current, error *problem) {
    const char *word = in->words[0];
    double values[3] = {0, 0, 0};
    if (strcmp(word, "newmtl") == 0) {
        if (!read_name(in, problem)) {
            return false;
        }
        bool known = find_material(world, in->words[1]) >= 0;
        *current = known ? -1 : add_material(world, in->words[1], (vec3){1, 1, 1});
        return true;
    }
    bool is_color = strcmp(word, "Kd") == 0 || strcmp(word, "Ks") == 0;
    if (!is_color && strcmp(word, "Ns") != 0) {
        return true;
    }
    if (!read_values(in, is_color ? 3 : 1, 3, values, problem)) {
        return false;
    }
    for (int i = 0; is_color && i < 3; i++) {
        if (values[i] < 0 || values[i] > 1) {
            return fail_line(in, problem, "the parts of a colour go from 0 to 1");
        }
        values[i] = linear_from_srgb(values[i]);
    }
    if (*current < 0) {
        return true; // the scene has its own material with this name
    }
    material *changed = &world->materials[*current];
    if (!is_color) {
        changed->exponent = (int)clamp(floor(values[0] + 0.5), 1, 10000);
    } else if (word[1] == 'd') {
        changed->color = (vec3){values[0], values[1], values[2]};
    } else {
        changed->shine = (vec3){values[0], values[1], values[2]};
    }
    return true;
}

static bool load_materials(const char *path, scene *world, error *problem) {
    lines *in = allocate(1, sizeof *in);
    bool read = open_lines(in, path, problem);
    if (read) {
        int current = -1, found;
        while (read && (found = next_line(in, problem)) != 0) {
            read = found > 0 && read_material_line(in, world, &current, problem);
        }
        close_lines(in);
    }
    free(in);
    return read;
}

// The number of something in its list of `count`, from an index that starts at 1 or goes back from the end.
// Moves `at` past the index.
static bool read_index(char **at, int count, int *number) {
    char *end;
    long index = strtol(*at, &end, 10);
    if (end == *at || index == 0 || index > count || index < -(long)count) {
        return false;
    }
    *number = (int)(index > 0 ? index - 1 : count + index);
    *at = end;
    return true;
}

// One corner: position, position/uv, position//normal or position/uv/normal.
static bool read_corner(const lines *in, char *word, const mesh *shape, triangle *corners, int i,
                        error *problem) {
    char *at = word;
    corners->uv[i] = corners->normal[i] = -1;
    bool right = read_index(&at, shape->position_count, &corners->position[i]);
    if (right && *at == '/') {
        at++;
        right = *at == '/' || read_index(&at, shape->uv_count, &corners->uv[i]);
        if (right && *at == '/') {
            at++;
            right = read_index(&at, shape->normal_count, &corners->normal[i]);
        }
    }
    return (right && *at == '\0') ||
           fail_line(in, problem,
                     "the corner %.40s is wrong, or uses something that is not above: there are %d `v`, %d "
                     "`vt` and %d `vn`",
                     word, shape->position_count, shape->uv_count, shape->normal_count);
}

static bool read_face(const lines *in, mesh *shape, int material, error *problem) {
    if (in->count < 4) {
        return fail_line(in, problem, "a face needs at least 3 corners, and here it has %d", in->count - 1);
    }
    triangle fan = {.material = material};
    for (int i = 1; i < in->count; i++) {
        // The first corner stays; the last one becomes the second, and a new one comes.
        int place = i < 3 ? i - 1 : 2;
        if (i > 3) {
            fan.position[1] = fan.position[2];
            fan.uv[1] = fan.uv[2];
            fan.normal[1] = fan.normal[2];
        }
        if (!read_corner(in, in->words[i], shape, &fan, place, problem)) {
            return false;
        }
        if (i >= 3) {
            add_triangle(shape, fan);
        }
    }
    return true;
}

static bool read_obj_line(const lines *in, scene *world, mesh *shape, int *current, error *problem) {
    const char *word = in->words[0];
    double values[3] = {0, 0, 0};
    if (strcmp(word, "v") == 0) {
        if (!read_values(in, 3, 3, values, problem)) {
            return false;
        }
        add_position(shape, (vec3){values[0], values[1], values[2]});
        return true;
    }
    if (strcmp(word, "vn") == 0) {
        if (!read_values(in, 3, 3, values, problem)) {
            return false;
        }
        add_normal(shape, (vec3){values[0], values[1], values[2]});
        return true;
    }
    if (strcmp(word, "vt") == 0) {
        if (!read_values(in, 1, 2, values, problem)) {
            return false;
        }
        add_uv(shape, values[0], values[1]);
        return true;
    }
    if (strcmp(word, "f") == 0) {
        if (*current < 0) {
            *current = find_material(world, "no material");
            *current = *current >= 0 ? *current : add_material(world, "no material", (vec3){0.5, 0.5, 0.5});
        }
        return read_face(in, shape, *current, problem);
    }
    if (strcmp(word, "usemtl") == 0) {
        if (!read_name(in, problem)) {
            return false;
        }
        *current = find_material(world, in->words[1]);
        return *current >= 0 || fail_line(in, problem, "there is no material named %s", in->words[1]);
    }
    if (strcmp(word, "mtllib") == 0) {
        char path[LINE_LENGTH];
        if (in->count != 2 || !path_beside(in->path, in->words[1], path, sizeof path)) {
            return fail_line(in, problem, "`mtllib` needs the name of one file, without spaces");
        }
        return load_materials(path, world, problem);
    }
    static const char *const PASSED_OVER[] = {"o", "g", "s", "l", "p"};
    for (size_t i = 0; i < sizeof PASSED_OVER / sizeof PASSED_OVER[0]; i++) {
        if (strcmp(word, PASSED_OVER[i]) == 0) {
            return true;
        }
    }
    return fail_line(in, problem, "`%.40s` is not a word that this reader of OBJ files knows", word);
}

bool load_obj(const char *path, scene *world, int first, mesh *shape, error *problem) {
    *shape = (mesh){0};
    lines *in = allocate(1, sizeof *in);
    bool read = open_lines(in, path, problem);
    if (read) {
        int current = first, found;
        while (read && (found = next_line(in, problem)) != 0) {
            read = found > 0 && read_obj_line(in, world, shape, &current, problem);
        }
        if (read && shape->triangle_count == 0) {
            read = fail(problem, "%s: there is no face in it", path);
        }
        close_lines(in);
    }
    free(in);
    if (!read) {
        free_mesh(shape);
    }
    return read;
}
