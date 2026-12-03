// rasteriser: draws a scene, or an OBJ file, as a picture.
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>

#include "cli.h"
#include "pipeline.h"

static const char HELP[] =
    "usage: rasteriser [options] FILE.scene|FILE.obj\n"
    "\n"
    "Draws a scene with triangles, a z-buffer and Phong lighting. The picture goes to build/pictures/.\n"
    "\n"
    "  --show WHAT         picture, or what a stage of the pipeline knows: points, wireframe, triangles,\n"
    "                      weights, depth, overdraw, normals, ambient, diffuse, highlights\n"
    "  --shading HOW       pixel (the light of each pixel) or flat (one light for each triangle)\n"
    "  --interpolation HOW perspective (correct) or affine (what happens without the division by w)\n"
    "  --keep-back-faces   draw the triangles that are seen from behind too\n";

static const struct {
    const char *name;
    view show;
} VIEWS[] = {{"picture", SHOW_PICTURE},     {"points", SHOW_POINTS},        {"wireframe", SHOW_WIREFRAME},
             {"triangles", SHOW_TRIANGLES}, {"weights", SHOW_WEIGHTS},      {"depth", SHOW_DEPTH},
             {"overdraw", SHOW_OVERDRAW},   {"normals", SHOW_NORMALS},      {"ambient", SHOW_AMBIENT},
             {"diffuse", SHOW_DIFFUSE},     {"highlights", SHOW_HIGHLIGHTS}};

static view read_view(const char *word) {
    for (size_t i = 0; i < sizeof VIEWS / sizeof VIEWS[0]; i++) {
        if (strcmp(word, VIEWS[i].name) == 0) {
            return VIEWS[i].show;
        }
    }
    wrong_usage("--show does not know %s", word);
}

// Whether the value of an option is the second of its two words.
static bool second_of(const char *option, const char *word, const char *first, const char *second) {
    if (strcmp(word, first) != 0 && strcmp(word, second) != 0) {
        wrong_usage("%s needs %s or %s, and not %s", option, first, second, word);
    }
    return strcmp(word, second) == 0;
}

static void read_command_line(int count, char **words, cli *options, settings *how) {
    for (int at = 1; at < count; at++) {
        const char *word = words[at];
        if (strcmp(word, "--help") == 0 || strcmp(word, "-h") == 0) {
            fputs(HELP, stdout);
            fputs(CLI_HELP, stdout);
            exit(0);
        } else if (strcmp(word, "--show") == 0) {
            how->show = read_view(option_value(count, words, &at));
        } else if (strcmp(word, "--shading") == 0) {
            how->flat = second_of(word, option_value(count, words, &at), "pixel", "flat");
        } else if (strcmp(word, "--interpolation") == 0) {
            how->affine = second_of(word, option_value(count, words, &at), "perspective", "affine");
        } else if (strcmp(word, "--keep-back-faces") == 0) {
            how->keep_back_faces = true;
        } else if (!read_cli_option(options, count, words, &at)) {
            wrong_usage("there is no option %s", word);
        }
    }
    if (options->scene == NULL) {
        wrong_usage("a scene is missing, such as scenes/bus-stop.scene");
    }
    if (options->width > MAX_SIDE / options->samples || options->height > MAX_SIDE / options->samples) {
        wrong_usage("with %d samples a side, the picture has at most %d pixels on each side",
                    options->samples, MAX_SIDE / options->samples);
    }
    how->width = options->width * options->samples;
    how->height = options->height * options->samples;
}

static image draw(const scene *world, const cli *options, const settings *how, pipeline_counts *counts) {
    image picture = render(world, how, counts);
    if (options->samples > 1) {
        image small = shrink(&picture, options->samples);
        free_image(&picture);
        picture = small;
    }
    return picture;
}

static void print_counts(const pipeline_counts *counts) {
    printf("  %9d triangles\n", counts->triangles);
    printf("  %9d outside the view\n", counts->outside);
    printf("  %9d seen from behind\n", counts->back_faces);
    printf("  %9d without an area on the screen\n", counts->empty);
    printf("  %9d drawn; %d triangles were clipped\n", counts->drawn, counts->clipped);
    printf("  %9" PRId64 " fragments, for %" PRId64 " pixels with something in front\n", counts->fragments,
           counts->pixels);
}

// The median time of each stage, with everything in memory again each time.
static void print_times(const scene *world, const cli *options, const settings *how, const char *path) {
    static const char *const STAGES[] = {
        "1  transform the vertices", "2  clip and cull", "3  rasterise", "4  shade",
        "5  mix the samples",        "6  write the file"};
    enum { STAGE_COUNT = sizeof STAGES / sizeof STAGES[0] };
    double times[STAGE_COUNT][MAX_RUNS], totals[MAX_RUNS];
    for (int run = 0; run < options->timing_runs; run++) {
        double clock[STAGE_COUNT + 1];
        frame drawn = create_frame(how->width, how->height);
        clock[0] = seconds_now();
        transform_vertices(&drawn, world);
        clock[1] = seconds_now();
        assemble_triangles(&drawn, world, how->keep_back_faces);
        clock[2] = seconds_now();
        rasterise(&drawn);
        clock[3] = seconds_now();
        image large = shade(&drawn, world, how);
        clock[4] = seconds_now();
        image small = shrink(&large, options->samples);
        clock[5] = seconds_now();
        error problem;
        if (!write_image(&small, path, &problem)) {
            fprintf(stderr, "%s\n", problem.text);
            exit(1);
        }
        clock[6] = seconds_now();
        for (int i = 0; i < STAGE_COUNT; i++) {
            times[i][run] = clock[i + 1] - clock[i];
        }
        totals[run] = clock[STAGE_COUNT] - clock[0];
        free_image(&small);
        free_image(&large);
        free_frame(&drawn);
    }
    printf("\n  %-27s %9s\n", "stage", "ms");
    for (int i = 0; i < STAGE_COUNT; i++) {
        printf("  %-27s %9.2f\n", STAGES[i], 1000 * median(times[i], options->timing_runs));
    }
    printf("  %-27s %9.2f\n", "all of them", 1000 * median(totals, options->timing_runs));
    printf("  the medians of %d runs, which do not add up exactly\n", options->timing_runs);
}

int main(int count, char **words) {
    cli options = default_cli();
    settings how = {0};
    read_command_line(count, words, &options, &how);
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
        pipeline_counts counts;
        image picture = draw(&world, &options, &how, &counts);
        bool written = write_image(&picture, path, &problem);
        if (written && !options.quiet) {
            printf("%s: %d x %d pixels, %d %s in each\n", path, options.width, options.height,
                   options.samples * options.samples, options.samples == 1 ? "sample" : "samples");
            if (number == 0) {
                print_counts(&counts);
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
    if (options.timing_runs > 0) {
        char path[LINE_LENGTH];
        picture_path(&options, "build/pictures", options.frames > 0 ? 0 : -1, path, sizeof path);
        print_times(&world, &options, &how, path);
    }
    free_scene(&world);
    return 0;
}
