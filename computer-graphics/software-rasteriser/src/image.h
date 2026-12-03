// Pictures. A pixel holds linear light: twice the number is twice the light, so light is added and averaged
// here. Colours are written in sRGB, as in CSS, in the scenes, in the MTL files and in the files of the
// pictures.
#ifndef IMAGE_H
#define IMAGE_H

#include "support.h"
#include "vec.h"

typedef struct {
    int width, height;
    vec3 *pixels; // from the top row to the bottom one
} image;

// From sRGB to linear light, both from 0 to 1.
double linear_from_srgb(double value);

// The linear light at which each level of sRGB, from 0 to 255, begins, and the level of a value.
void srgb_steps(double steps[256]);
int srgb_level(const double steps[256], double value);

image create_image(int width, int height);
void free_image(image *picture);

// A picture that is `factor` times smaller on each side: each pixel is the mean light of a square of them.
image shrink(const image *large, int factor);

// Writes a PPM file (P6, one byte for each colour), or a BMP file when the name ends with .bmp.
bool write_image(const image *picture, const char *path, error *problem);

// Draws the picture as text, `columns` characters wide: two pixels in each character with colours, and
// without them one character that has more ink where there is more light.
void print_image(const image *picture, int columns, bool colors, FILE *out);

#endif
