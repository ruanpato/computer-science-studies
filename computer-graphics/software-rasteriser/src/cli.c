#include "cli.h"

#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "pipeline.h"

#ifdef _WIN32
#include <io.h>
#define isatty _isatty
#else
#include <unistd.h>
#endif

const char CLI_HELP[] =
    "  -o, --output FILE   where the picture goes: a PPM file, or BMP when the name ends with .bmp\n"
    "  --size WxH          the size in pixels (640x400)\n"
    "  --samples N         N x N samples in each pixel, from 1 to 8 (1), for smooth borders\n"
    "  --preview [COLUMNS] draw the picture in the terminal too, 100 characters wide or as many as COLUMNS\n"
    "  --quiet             print nothing about the picture, only its preview\n"
    "  --no-color          a preview without colours; so does the variable NO_COLOR\n"
    "  --orbit DEGREES     take the camera around its target\n"
    "  --frames N          a full turn around the target in N pictures, with numbers in their names\n"
    "  --timing RUNS       draw RUNS times and print the median time of each stage\n";

cli default_cli(void) {
    const char *no_color = getenv("NO_COLOR");
    return (cli){.width = 640,
                 .height = 400,
                 .samples = 1,
                 .colors = isatty(1) && (no_color == NULL || no_color[0] == '\0')};
}

void wrong_usage(const char *format, ...) {
    va_list values;
    va_start(values, format);
    vfprintf(stderr, format, values);
    va_end(values);
    fputs("\nrun the program with --help to see its options\n", stderr);
    exit(2);
}

const char *option_value(int count, char **words, int *at) {
    if (*at + 1 >= count) {
        wrong_usage("%s needs a value", words[*at]);
    }
    return words[++*at];
}

static int integer_value(int count, char **words, int *at, int least, int most) {
    const char *option = words[*at], *word = option_value(count, words, at);
    int value;
    if (!read_integer(word, least, most, &value)) {
        wrong_usage("%s needs a whole number from %d to %d, and not %s", option, least, most, word);
    }
    return value;
}

static void read_size(cli *options, const char *word) {
    char width[16] = "";
    size_t digits = strcspn(word, "x");
    if (digits < sizeof width) {
        memcpy(width, word, digits);
    }
    if (word[digits] != 'x' || !read_integer(width, 1, MAX_SIDE, &options->width) ||
        !read_integer(word + digits + 1, 1, MAX_SIDE, &options->height)) {
        wrong_usage("--size needs something like 640x400, with sides of at most %d pixels, and not %s",
                    MAX_SIDE, word);
    }
}

bool read_cli_option(cli *options, int count, char **words, int *at) {
    const char *word = words[*at];
    if (strcmp(word, "-o") == 0 || strcmp(word, "--output") == 0) {
        options->output = option_value(count, words, at);
    } else if (strcmp(word, "--size") == 0) {
        read_size(options, option_value(count, words, at));
    } else if (strcmp(word, "--samples") == 0) {
        options->samples = integer_value(count, words, at, 1, MAX_SAMPLES);
    } else if (strcmp(word, "--preview") == 0) {
        options->columns = 100;
        if (*at + 1 < count && read_integer(words[*at + 1], 10, 400, &options->columns)) {
            ++*at;
        }
    } else if (strcmp(word, "--quiet") == 0) {
        options->quiet = true;
    } else if (strcmp(word, "--no-color") == 0) {
        options->colors = false;
    } else if (strcmp(word, "--color") == 0) {
        options->colors = true;
    } else if (strcmp(word, "--orbit") == 0) {
        const char *value = option_value(count, words, at);
        if (!read_number(value, &options->orbit)) {
            wrong_usage("--orbit needs a number of degrees, and not %s", value);
        }
    } else if (strcmp(word, "--frames") == 0) {
        options->frames = integer_value(count, words, at, 1, MAX_FRAMES);
    } else if (strcmp(word, "--timing") == 0) {
        options->timing_runs = integer_value(count, words, at, 1, MAX_RUNS);
    } else if (word[0] == '-' && word[1] != '\0') {
        return false;
    } else if (options->scene != NULL) {
        wrong_usage("one scene at a time: %s or %s", options->scene, word);
    } else {
        options->scene = word;
    }
    return true;
}

void picture_path(const cli *options, const char *folder, int number, char *path, size_t size) {
    const char *from = options->output != NULL ? options->output : options->scene;
    const char *slash = strrchr(from, '/');
    const char *name = slash == NULL ? from : slash + 1;
    const char *dot = options->output != NULL ? strrchr(name, '.') : strchr(name, '.');
    int stem = dot == NULL ? (int)strlen(from) : (int)(dot - from);
    const char *extension = options->output == NULL ? ".ppm" : dot == NULL ? "" : dot;
    char digits[16] = "";
    if (number >= 0) {
        snprintf(digits, sizeof digits, "-%03d", number);
    }
    int written = options->output != NULL ? snprintf(path, size, "%.*s%s%s", stem, from, digits, extension)
                                          : snprintf(path, size, "%s/%.*s%s%s", folder,
                                                     stem - (int)(name - from), name, digits, extension);
    if (written < 0 || (size_t)written >= size) {
        wrong_usage("the name of the picture is too long");
    }
}

double seconds_now(void) {
    struct timespec now;
    timespec_get(&now, TIME_UTC);
    return (double)now.tv_sec + 1e-9 * (double)now.tv_nsec;
}

static int compare(const void *a, const void *b) {
    double one = *(const double *)a, other = *(const double *)b;
    return (one > other) - (one < other);
}

double median(double *values, int count) {
    qsort(values, (size_t)count, sizeof *values, compare);
    return count % 2 == 1 ? values[count / 2] : (values[count / 2 - 1] + values[count / 2]) / 2;
}
