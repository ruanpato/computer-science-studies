// How far two pictures are from each other, in the levels that a file would have.
#ifndef COMPARE_H
#define COMPARE_H

#include "image.h"

typedef struct {
    int pixels; // with a colour that is more than 1 level away
    int levels; // the largest distance, from 0 to 255
} image_difference;

// The pictures have the same size.
image_difference compare_images(const image *one, const image *other);

#endif
