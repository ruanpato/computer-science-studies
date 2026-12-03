#include "image.h"

#include <errno.h>
#include <stdlib.h>
#include <string.h>

#include "numbers.h"

double linear_from_srgb(double value) {
    if (value <= 0.04045) {
        return value / 12.92;
    }
    // x^2.4 is x^2 times the fifth root of x^2.
    double square = power((value + 0.055) / 1.055, 2);
    return square * fifth_root(square);
}

// A value has the level that is nearest to it, so a level begins half a level below itself.
void srgb_steps(double steps[256]) {
    steps[0] = 0;
    for (int level = 1; level < 256; level++) {
        steps[level] = linear_from_srgb((level - 0.5) / 255);
    }
}

// The highest level that begins at the value or below it, by binary search.
int srgb_level(const double steps[256], double value) {
    int level = 0;
    for (int step = 128; step > 0; step /= 2) {
        if (value >= steps[level + step]) {
            level += step;
        }
    }
    return level;
}

image create_image(int width, int height) {
    return (image){width, height, allocate((size_t)width * (size_t)height, sizeof(vec3))};
}

void free_image(image *picture) {
    free(picture->pixels);
    picture->pixels = NULL;
}

// The mean of the rectangle of `width` by `height` pixels whose first corner is at (x, y).
static vec3 mean(const image *picture, int x, int y, int width, int height) {
    vec3 sum = {0, 0, 0};
    for (int row = y; row < y + height; row++) {
        for (int column = x; column < x + width; column++) {
            sum = add(sum, picture->pixels[(size_t)row * (size_t)picture->width + (size_t)column]);
        }
    }
    return scale(sum, 1.0 / ((double)width * height));
}

image shrink(const image *large, int factor) {
    image small = create_image(large->width / factor, large->height / factor);
    vec3 *pixel = small.pixels;
    for (int y = 0; y < small.height; y++) {
        for (int x = 0; x < small.width; x++) {
            *pixel++ = mean(large, x * factor, y * factor, factor, factor);
        }
    }
    return small;
}

// The numbers of the headers of a BMP file have their lowest byte first.
static unsigned char *put_number(unsigned char *at, unsigned value, int bytes) {
    for (int i = 0; i < bytes; i++) {
        *at++ = (unsigned char)(value >> (8 * i) & 255);
    }
    return at;
}

// BITMAPFILEHEADER and BITMAPINFOHEADER, for 24 bits a pixel and no compression.
static size_t bmp_header(unsigned char header[54], int width, int height, unsigned row_size) {
    unsigned data = row_size * (unsigned)height;
    unsigned char *at = header;
    *at++ = 'B';
    *at++ = 'M';
    at = put_number(at, 54 + data, 4);
    at = put_number(at, 0, 4);
    at = put_number(at, 54, 4); // where the pixels are
    at = put_number(at, 40, 4); // the size of the second header
    at = put_number(at, (unsigned)width, 4);
    at = put_number(at, (unsigned)height, 4);
    at = put_number(at, 1, 2);
    at = put_number(at, 24, 2);
    at = put_number(at, 0, 4);
    at = put_number(at, data, 4);
    at = put_number(at, 2835, 4); // 72 dots an inch, in dots a metre
    at = put_number(at, 2835, 4);
    at = put_number(at, 0, 4); // no palette
    put_number(at, 0, 4);
    return 54;
}

bool write_image(const image *picture, const char *path, error *problem) {
    FILE *out = fopen(path, "wb");
    if (out == NULL) {
        return fail(problem, "%s: %s", path, strerror(errno));
    }
    size_t name = strlen(path);
    bool bmp = name >= 4 && strcmp(path + name - 4, ".bmp") == 0;
    size_t width = (size_t)picture->width, row_size = 3 * width;
    if (bmp) {
        unsigned char header[54];
        row_size = (row_size + 3) / 4 * 4;
        fwrite(header, 1, bmp_header(header, picture->width, picture->height, (unsigned)row_size), out);
    } else {
        fprintf(out, "P6\n%d %d\n255\n", picture->width, picture->height);
    }
    double steps[256];
    srgb_steps(steps);
    unsigned char *row = allocate(row_size, 1);
    for (int i = 0; i < picture->height; i++) {
        // A BMP file has the bottom row first, and blue before red.
        const vec3 *pixels = picture->pixels + width * (size_t)(bmp ? picture->height - 1 - i : i);
        for (size_t x = 0; x < width; x++) {
            row[3 * x + (bmp ? 2 : 0)] = (unsigned char)srgb_level(steps, pixels[x].x);
            row[3 * x + 1] = (unsigned char)srgb_level(steps, pixels[x].y);
            row[3 * x + (bmp ? 0 : 2)] = (unsigned char)srgb_level(steps, pixels[x].z);
        }
        fwrite(row, 1, row_size, out);
    }
    free(row);
    bool written = !ferror(out);
    if (fclose(out) != 0 || !written) {
        return fail(problem, "%s: the picture could not be written", path);
    }
    return true;
}

// The mean of one cell of the grid that the text divides the picture into.
static vec3 cell(const image *picture, int x, int y, int columns, int rows) {
    int left = (int)((long long)x * picture->width / columns);
    int top = (int)((long long)y * picture->height / rows);
    int right = (int)((long long)(x + 1) * picture->width / columns);
    int bottom = (int)((long long)(y + 1) * picture->height / rows);
    return mean(picture, left, top, right > left ? right - left : 1, bottom > top ? bottom - top : 1);
}

// The level of the brightness that people see in a colour.
static int brightness(const double steps[256], vec3 light) {
    return srgb_level(steps, 0.2126 * light.x + 0.7152 * light.y + 0.0722 * light.z);
}

// The character with the most ink for the brightest cell, and a space for the darkest one.
static void print_ink(const image *picture, const double steps[256], int columns, int rows, FILE *out) {
    static const char INK[] = " .:-=+*#%@";
    int *levels = allocate((size_t)columns * (size_t)rows, sizeof(int)), darkest = 255, brightest = 0;
    for (int i = 0; i < columns * rows; i++) {
        levels[i] = brightness(steps, cell(picture, i % columns, i / columns, columns, rows));
        darkest = levels[i] < darkest ? levels[i] : darkest;
        brightest = levels[i] > brightest ? levels[i] : brightest;
    }
    for (int i = 0; i < columns * rows; i++) {
        fputc(INK[(levels[i] - darkest) * 10 / (brightest - darkest + 1)], out);
        if (i % columns == columns - 1) {
            fputc('\n', out);
        }
    }
    free(levels);
}

void print_image(const image *picture, int columns, bool colors, FILE *out) {
    double steps[256];
    srgb_steps(steps);
    columns = columns < picture->width ? columns : picture->width;
    // A character is about twice as high as it is wide.
    int rows = (int)((long long)columns * picture->height / picture->width / 2);
    rows = rows > 0 ? rows : 1;
    if (!colors) {
        print_ink(picture, steps, columns, rows, out);
        return;
    }
    for (int y = 0; y < rows; y++) {
        for (int x = 0; x < columns; x++) {
            vec3 above = cell(picture, x, 2 * y, columns, 2 * rows);
            vec3 below = cell(picture, x, 2 * y + 1, columns, 2 * rows);
            fprintf(out, "\033[38;2;%d;%d;%d;48;2;%d;%d;%dm▀", srgb_level(steps, above.x),
                    srgb_level(steps, above.y), srgb_level(steps, above.z), srgb_level(steps, below.x),
                    srgb_level(steps, below.y), srgb_level(steps, below.z));
        }
        fputs("\033[0m\n", out);
    }
}
