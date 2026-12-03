// tracer: draws a scene, or an OBJ file, by following rays of light backwards.
#define _DEFAULT_SOURCE // for the number of processors
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>
#ifndef _WIN32
#include <unistd.h>
#endif

#include "cli.h"
#include "compare.h"
#include "pipeline.h"
#include "tracer.h"

static const char HELP[] =
    "usage: tracer [options] FILE.scene|FILE.obj\n"
    "\n"
    "Draws a scene with rays: shadows, mirrors and glass. The picture goes to build/pictures/.\n"
    "\n"
    "  --bounces N         how many times a ray is reflected or refracted, from 0 to 16 (6)\n"
    "  --threads N         how many threads draw the picture, from 1 to 256 (one for each processor)\n"
    "  --no-shadows        every light reaches every surface, as in the rasteriser\n"
    "  --triangles         draw the spheres and the planes with triangles too, as the rasteriser does\n"
    "  --no-offset         start the rays that leave a surface exactly on it, to see what goes wrong\n"
    "  --show WHAT         picture, or work: how many boxes and shapes each pixel asks\n"
    "  --compare           draw the scene with the rasteriser too, and print where the pictures differ\n";

// What the options of this program choose, besides the ones of cli.h.
typedef struct {
    tracing how;
    bool triangles, compare;
} choices;

static int processors(void) {
#ifdef _SC_NPROCESSORS_ONLN
    long count = sysconf(_SC_NPROCESSORS_ONLN);
    return count < 1 ? 1 : count > MAX_THREADS ? MAX_THREADS : (int)count;
#else
    return 4;
#endif
}

static int number_option(int count, char **words, int *at, int least, int most) {
    const char *option = words[*at], *word = option_value(count, words, at);
    int value;
    if (!read_integer(word, least, most, &value)) {
        wrong_usage("%s needs a whole number from %d to %d, and not %s", option, least, most, word);
    }
    return value;
}

static void read_command_line(int count, char **words, cli *options, choices *chosen) {
    tracing *how = &chosen->how;
    for (int at = 1; at < count; at++) {
        const char *word = words[at];
        if (strcmp(word, "--help") == 0 || strcmp(word, "-h") == 0) {
            fputs(HELP, stdout);
            fputs(CLI_HELP, stdout);
            exit(0);
        } else if (strcmp(word, "--bounces") == 0) {
            how->bounces = number_option(count, words, &at, 0, MAX_BOUNCES);
        } else if (strcmp(word, "--threads") == 0) {
            how->threads = number_option(count, words, &at, 1, MAX_THREADS);
        } else if (strcmp(word, "--no-shadows") == 0) {
            how->no_shadows = true;
        } else if (strcmp(word, "--triangles") == 0) {
            chosen->triangles = true;
        } else if (strcmp(word, "--no-offset") == 0) {
            how->no_offset = true;
        } else if (strcmp(word, "--show") == 0) {
            const char *what = option_value(count, words, &at);
            if (strcmp(what, "picture") != 0 && strcmp(what, "work") != 0) {
                wrong_usage("--show needs picture or work, and not %s", what);
            }
            how->show_work = what[0] == 'w';
        } else if (strcmp(word, "--compare") == 0) {
            chosen->compare = true;
        } else if (!read_cli_option(options, count, words, &at)) {
            wrong_usage("there is no option %s", word);
        }
    }
    if (options->scene == NULL) {
        wrong_usage("a scene is missing, such as scenes/mirage.scene");
    }
    if (chosen->compare &&
        (options->width > MAX_SIDE / options->samples || options->height > MAX_SIDE / options->samples)) {
        wrong_usage("with %d samples a side, the rasteriser draws at most %d pixels on each side",
                    options->samples, MAX_SIDE / options->samples);
    }
    how->width = options->width;
    how->height = options->height;
    how->samples = options->samples;
}

static image draw(const scene *world, const choices *chosen, ray_counts *counts) {
    tree shapes = build_tree(world, chosen->triangles);
    image picture = trace(&shapes, &chosen->how, counts);
    free_tree(&shapes);
    return picture;
}

static void print_counts(const scene *world, const choices *chosen, const ray_counts *counts) {
    tree shapes = build_tree(world, chosen->triangles);
    int exact = 0;
    for (int i = 0; i < shapes.piece_count; i++) {
        exact += shapes.pieces[i].triangle < 0;
    }
    printf("  %10d exact spheres and planes, and %d triangles\n", exact, shapes.piece_count - exact);
    printf("  %10d boxes around them, in a tree %d levels deep\n", shapes.node_count, shapes.depth + 1);
    free_tree(&shapes);
    int64_t rays = counts->camera + counts->shadow + counts->reflected + counts->refracted;
    printf("  %10" PRId64 " rays from the camera, %" PRId64 " to the lights, %" PRId64 " reflected, %" PRId64
           " refracted\n",
           counts->camera, counts->shadow, counts->reflected, counts->refracted);
    printf("  %10.1f boxes and %.1f shapes asked for each ray\n", (double)counts->boxes / (double)rays,
           (double)counts->shapes / (double)rays);
}

// The median times, with the tree built again each time.
static void print_times(const scene *world, const cli *options, const choices *chosen, const char *path) {
    static const char *const STAGES[] = {"1  build the tree", "2  follow the rays", "3  write the file"};
    enum { STAGE_COUNT = sizeof STAGES / sizeof STAGES[0] };
    double times[STAGE_COUNT][MAX_RUNS], totals[MAX_RUNS];
    for (int run = 0; run < options->timing_runs; run++) {
        double clock[STAGE_COUNT + 1];
        ray_counts counts;
        error problem;
        clock[0] = seconds_now();
        tree shapes = build_tree(world, chosen->triangles);
        clock[1] = seconds_now();
        image picture = trace(&shapes, &chosen->how, &counts);
        clock[2] = seconds_now();
        if (!write_image(&picture, path, &problem)) {
            fprintf(stderr, "%s\n", problem.text);
            exit(1);
        }
        clock[3] = seconds_now();
        for (int i = 0; i < STAGE_COUNT; i++) {
            times[i][run] = clock[i + 1] - clock[i];
        }
        totals[run] = clock[STAGE_COUNT] - clock[0];
        free_tree(&shapes);
        free_image(&picture);
    }
    printf("\n  %-27s %9s\n", "stage", "ms");
    for (int i = 0; i < STAGE_COUNT; i++) {
        printf("  %-27s %9.2f\n", STAGES[i], 1000 * median(times[i], options->timing_runs));
    }
    printf("  %-27s %9.2f\n", "all of them", 1000 * median(totals, options->timing_runs));
    printf("  the medians of %d runs with %d %s, which do not add up exactly\n", options->timing_runs,
           chosen->how.threads, chosen->how.threads == 1 ? "thread" : "threads");
}

// Draws the scene with the rasteriser and then with rays, a step at a time from the same picture to the whole
// one, and prints how many pixels are not the ones of the rasteriser.
static void compare(const scene *world, const cli *options, const choices *chosen) {
    settings plain = {.width = options->width * options->samples,
                      .height = options->height * options->samples};
    int runs = options->timing_runs > 0 ? options->timing_runs : 1;
    double times[MAX_RUNS];
    image expected = {0};
    for (int run = 0; run < runs; run++) {
        free_image(&expected);
        double start = seconds_now();
        image large = render(world, &plain, NULL);
        expected = shrink(&large, options->samples);
        times[run] = seconds_now() - start;
        free_image(&large);
    }
    static const struct {
        const char *name;
        bool triangles, no_shadows, no_bounces;
    } STEPS[] = {{"rays, the same triangles", true, true, true},
                 {"and exact spheres and planes", false, true, true},
                 {"and shadows", false, false, true},
                 {"and mirrors and glass", false, false, false}};
    printf("\n  %-31s %10s %8s %8s %10s\n", "", "different", "", "largest", "ms");
    printf("  %-31s %10s %8s %8s %10.1f\n", "the rasteriser", "", "", "", 1000 * median(times, runs));
    for (size_t i = 0; i < sizeof STEPS / sizeof STEPS[0]; i++) {
        choices step = *chosen;
        step.triangles = STEPS[i].triangles || chosen->triangles;
        step.how.no_shadows = STEPS[i].no_shadows || chosen->how.no_shadows;
        step.how.bounces = STEPS[i].no_bounces ? 0 : chosen->how.bounces;
        step.how.show_work = false;
        image_difference difference = {0, 0};
        for (int run = 0; run < runs; run++) {
            ray_counts counts;
            double start = seconds_now();
            image picture = draw(world, &step, &counts);
            times[run] = seconds_now() - start;
            difference = compare_images(&expected, &picture);
            free_image(&picture);
        }
        printf("  %-31s %10d %7.2f%% %8d %10.1f\n", STEPS[i].name, difference.pixels,
               100.0 * difference.pixels / ((double)options->width * options->height), difference.levels,
               1000 * median(times, runs));
    }
    printf(
        "  different: pixels with a colour that is more than 1 level of 255 away; largest: the levels of the "
        "worst one\n");
    free_image(&expected);
}

int main(int count, char **words) {
    cli options = default_cli();
    choices chosen = {.how = {.bounces = 6, .threads = processors()}};
    read_command_line(count, words, &options, &chosen);
    scene world;
    error problem;
    if (!load_scene(&world, options.scene, &problem)) {
        fprintf(stderr, "%s\n", problem.text);
        return 1;
    }
    vec3 eye = world.eye;

    int pictures = options.frames > 0 ? options.frames : 1;
    for (int number = 0; number < pictures; number++) {
        char path[LINE_LENGTH];
        picture_path(&options, "build/pictures", options.frames > 0 ? number : -1, path, sizeof path);
        world.eye = eye;
        orbit_camera(&world, options.orbit + 360.0 * number / pictures);
        ray_counts counts;
        image picture = draw(&world, &chosen, &counts);
        bool written = write_image(&picture, path, &problem);
        if (written && !options.quiet) {
            printf("%s: %d x %d pixels, %d %s in each\n", path, options.width, options.height,
                   options.samples * options.samples, options.samples == 1 ? "sample" : "samples");
            if (number == 0) {
                print_counts(&world, &chosen, &counts);
            }
        }
        if (written && options.columns > 0) {
            print_image(&picture, options.columns, options.colors, stdout);
        }
        free_image(&picture);
        if (!written) {
            fprintf(stderr, "%s\n", problem.text);
            free_scene(&world);
            return 1;
        }
    }
    if (chosen.compare) {
        compare(&world, &options, &chosen);
    } else if (options.timing_runs > 0) {
        char path[LINE_LENGTH];
        picture_path(&options, "build/pictures", options.frames > 0 ? 0 : -1, path, sizeof path);
        print_times(&world, &options, &chosen, path);
    }
    free_scene(&world);
    return 0;
}
