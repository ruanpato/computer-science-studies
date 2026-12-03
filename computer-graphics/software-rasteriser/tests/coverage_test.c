// Coverage and barycentric coordinates, with triangles that are already on the screen.
#include "check.h"
#include "pipeline.h"

enum { SIDE = 48 };

// A triangle with its corners in 1/256 of a pixel, in either order.
static void put(frame *drawn, const int32_t x[3], const int32_t y[3], int number) {
    screen_triangle piece = {.triangle = number};
    if (set_corners(&piece, x, y) < 0) {
        set_corners(&piece, (int32_t[3]){x[0], x[2], x[1]}, (int32_t[3]){y[0], y[2], y[1]});
    }
    if (piece.area > 0) {
        drawn->triangles = with_room(drawn->triangles, drawn->triangle_count, sizeof piece);
        drawn->triangles[drawn->triangle_count++] = piece;
    }
}

static void empty(frame *drawn) {
    free(drawn->triangles);
    drawn->triangles = NULL;
    drawn->triangle_count = 0;
    drawn->counts = (pipeline_counts){0};
}

// The picture of the pixels that a triangle covers, one character each.
static void check_picture(const int32_t x[3], const int32_t y[3], const char *expected) {
    frame drawn = create_frame(6, 6);
    put(&drawn, x, y, 0);
    rasterise(&drawn);
    char picture[6 * 7 + 1];
    for (int i = 0, at = 0; i < 36; i++) {
        picture[at++] = drawn.layers[i] == 1 ? '#' : drawn.layers[i] == 0 ? '.' : '?';
        if (i % 6 == 5) {
            picture[at++] = '\n';
            picture[at] = '\0';
        }
    }
    check(strcmp(picture, expected) == 0, __FILE__, __LINE__, "the covered pixels are the expected ones");
    if (strcmp(picture, expected) != 0) {
        printf("expected\n%sand found\n%s", expected, picture);
    }
    free_frame(&drawn);
}

static void cover_by_hand(void) {
    const int PIXEL = SUBPIXELS, HALF = SUBPIXELS / 2;
    // The long side goes through the middles of the pixels of a diagonal, from (4.5, 0.5) to (0.5, 4.5), and
    // it is the right side of this triangle, so they are not covered.
    check_picture((int32_t[3]){0, 5 * PIXEL, 0}, (int32_t[3]){0, 0, 5 * PIXEL},
                  "####..\n"
                  "###...\n"
                  "##....\n"
                  "#.....\n"
                  "......\n"
                  "......\n");
    // The same diagonal is the left side of the other half of the square, and this one has them.
    check_picture((int32_t[3]){5 * PIXEL, 5 * PIXEL, 0}, (int32_t[3]){0, 5 * PIXEL, 5 * PIXEL},
                  "....#.\n"
                  "...##.\n"
                  "..###.\n"
                  ".####.\n"
                  "#####.\n"
                  "......\n");
    // Corners at the middles of pixels: the top row and the left column are covered, the bottom and the right
    // are not.
    check_picture((int32_t[3]){PIXEL + HALF, 4 * PIXEL + HALF, PIXEL + HALF},
                  (int32_t[3]){PIXEL + HALF, PIXEL + HALF, 4 * PIXEL + HALF},
                  "......\n"
                  ".###..\n"
                  ".##...\n"
                  ".#....\n"
                  "......\n"
                  "......\n");
    passed("a triangle covers the pixels whose middles are inside it, or on its top or left sides");
}

static void weigh_by_hand(void) {
    // Corners at (0, 0), (4, 0) and (0, 4): the point (1, 1) has half of the first corner and a quarter of
    // each other.
    const int32_t x[3] = {0, 4 * SUBPIXELS, 0}, y[3] = {0, 0, 4 * SUBPIXELS};
    screen_triangle piece;
    CHECK(set_corners(&piece, x, y) == 16LL * SUBPIXELS * SUBPIXELS);
    double weights[3];
    for (int i = 0; i < 3; i++) {
        int a = (i + 1) % 3, b = (i + 2) % 3;
        weights[i] = (double)edge(x[a], y[a], x[b], y[b], SUBPIXELS, SUBPIXELS) / (double)piece.area;
    }
    CHECK(weights[0] == 0.5 && weights[1] == 0.25 && weights[2] == 0.25);
    // Outside, the weight of the corner on the other side of the edge is negative: at (4, 4) it is -1.
    CHECK(edge(x[1], y[1], x[2], y[2], 4 * SUBPIXELS, 4 * SUBPIXELS) == -piece.area);
    passed("the barycentric coordinates are the ones worked out by hand, inside and outside");
}

// Random triangles with corners on and off the middles of the pixels, against a test of each pixel in exact
// arithmetic.
static void compare_with_every_pixel(void) {
    frame drawn = create_frame(SIDE, SIDE);
    for (int round = 0; round < 3000; round++) {
        int32_t x[3], y[3];
        for (int i = 0; i < 3; i++) {
            int step = round % 3 == 0 ? SUBPIXELS / 2 : round % 3 == 1 ? 1 : 64;
            x[i] = random_between(-20 * SUBPIXELS / step, (SIDE + 20) * SUBPIXELS / step) * step;
            y[i] = random_between(-20 * SUBPIXELS / step, (SIDE + 20) * SUBPIXELS / step) * step;
        }
        put(&drawn, x, y, 0);
        rasterise(&drawn);
        for (int pixel = 0; pixel < SIDE * SIDE && drawn.triangle_count > 0; pixel++) {
            const screen_triangle *piece = &drawn.triangles[0];
            // The middle of the pixel, moved right by very little and down by much less, is never on a side.
            // This is another way to say that the top and the left sides belong to the triangle.
            int32_t px = pixel % SIDE * SUBPIXELS + SUBPIXELS / 2,
                    py = pixel / SIDE * SUBPIXELS + SUBPIXELS / 2;
            bool covered = true;
            for (int i = 0; i < 3; i++) {
                int a = i, b = (i + 1) % 3;
                int64_t value = edge(piece->x[a], piece->y[a], piece->x[b], piece->y[b], px, py);
                int64_t moved_right = -(int64_t)(piece->y[b] - piece->y[a]),
                        moved_down = piece->x[b] - piece->x[a];
                covered = covered && (value != 0         ? value > 0
                                      : moved_right != 0 ? moved_right > 0
                                                         : moved_down > 0);
            }
            if (drawn.layers[pixel] != covered) {
                CHECK(drawn.layers[pixel] == covered);
            }
        }
        empty(&drawn);
    }
    free_frame(&drawn);
    passed("3,000 random triangles cover the same pixels as a test of every pixel in exact arithmetic");
}

// A grid of squares whose inner corners are moved at random, each square cut by one of its diagonals: the
// triangles cover the screen, and each pixel has to belong to one of them.
static void cover_once(void) {
    enum { CELLS = 8 };
    frame drawn = create_frame(SIDE, SIDE);
    for (int round = 0; round < 200; round++) {
        int step = round % 2 == 0 ? SUBPIXELS / 2 : 1, cell = SIDE / CELLS * SUBPIXELS,
            reach = cell / 4 / step;
        int32_t x[CELLS + 1][CELLS + 1], y[CELLS + 1][CELLS + 1];
        for (int i = 0; i <= CELLS; i++) {
            for (int j = 0; j <= CELLS; j++) {
                x[i][j] = j * cell + (j % CELLS == 0 ? 0 : random_between(-reach, reach) * step);
                y[i][j] = i * cell + (i % CELLS == 0 ? 0 : random_between(-reach, reach) * step);
            }
        }
        for (int i = 0; i < CELLS; i++) {
            for (int j = 0; j < CELLS; j++) {
                int32_t cx[4] = {x[i][j], x[i][j + 1], x[i + 1][j + 1], x[i + 1][j]};
                int32_t cy[4] = {y[i][j], y[i][j + 1], y[i + 1][j + 1], y[i + 1][j]};
                int first = random_between(0, 1), second = first + 1, third = first + 2,
                    last = (first + 3) % 4;
                put(&drawn, (int32_t[3]){cx[first], cx[second], cx[third]},
                    (int32_t[3]){cy[first], cy[second], cy[third]}, 0);
                put(&drawn, (int32_t[3]){cx[first], cx[third], cx[last]},
                    (int32_t[3]){cy[first], cy[third], cy[last]}, 1);
            }
        }
        rasterise(&drawn);
        for (int pixel = 0; pixel < SIDE * SIDE; pixel++) {
            if (drawn.layers[pixel] != 1) {
                CHECK(drawn.layers[pixel] == 1);
            }
        }
        CHECK(drawn.counts.fragments == SIDE * SIDE);
        empty(&drawn);
    }
    free_frame(&drawn);
    passed("in 200 meshes that cover the screen, each pixel is painted once: no holes, and nothing twice");
}

// Fans about a corner that is exactly at the middle of a pixel: one of the triangles has that pixel.
static void share_a_corner(void) {
    frame drawn = create_frame(9, 9);
    const int32_t MIDDLE = 4 * SUBPIXELS + SUBPIXELS / 2, SIZE = 9 * SUBPIXELS;
    for (int blades = 3; blades <= 16; blades++) {
        // The corners around are at random places of the border of the screen, in order.
        int32_t around[17];
        for (int i = 0; i < blades; i++) {
            around[i] = (int32_t)((i + 0.9 * random_share()) * 4 * SIZE / blades);
        }
        around[blades] = around[0] + 4 * SIZE;
        bool wide = false; // a blade that goes half way around the middle is not a triangle about it
        int32_t x[17], y[17];
        for (int i = 0; i <= blades; i++) {
            int32_t at = around[i] % (4 * SIZE), side = at / SIZE, along = at % SIZE;
            x[i] = side == 0 ? along : side == 1 ? SIZE : side == 2 ? SIZE - along : 0;
            y[i] = side == 0 ? 0 : side == 1 ? along : side == 2 ? SIZE : SIZE - along;
            wide = wide || (i > 0 && edge(MIDDLE, MIDDLE, x[i - 1], y[i - 1], x[i], y[i]) <= 0);
        }
        for (int i = 0; i < blades && !wide; i++) {
            put(&drawn, (int32_t[3]){MIDDLE, x[i], x[i + 1]}, (int32_t[3]){MIDDLE, y[i], y[i + 1]}, i);
        }
        rasterise(&drawn);
        CHECK(wide || drawn.layers[4 * 9 + 4] == 1);
        empty(&drawn);
    }
    free_frame(&drawn);
    passed("of the triangles that meet at the middle of a pixel, one has the pixel");
}

static void hide_by_depth(void) {
    frame drawn = create_frame(8, 8);
    const int32_t x[3] = {0, 16 * SUBPIXELS, 0}, y[3] = {0, 0, 16 * SUBPIXELS};
    for (int i = 0; i < 4; i++) {
        put(&drawn, x, y, i);
        for (int corner = 0; corner < 3; corner++) {
            drawn.triangles[i].depth[corner] = (double[4]){0.5, 0.25, 0.25, 0.75}[i];
        }
    }
    rasterise(&drawn);
    for (int pixel = 0; pixel < 64; pixel++) {
        CHECK(drawn.front[pixel] == 1 && drawn.depths[pixel] == 0.25 && drawn.layers[pixel] == 4);
    }
    // A triangle that goes through another one: the first is nearer at the left, the second at the right.
    empty(&drawn);
    put(&drawn, x, y, 0);
    put(&drawn, x, y, 1);
    for (int corner = 0; corner < 3; corner++) {
        drawn.triangles[0].depth[corner] = (double[3]){0, 1, 0}[corner]; // x / 16
        drawn.triangles[1].depth[corner] = 0.25;                         // the same depth at x = 4
    }
    rasterise(&drawn);
    for (int pixel = 0; pixel < 64; pixel++) {
        CHECK(drawn.front[pixel] == (pixel % 8 >= 4));
    }
    free_frame(&drawn);
    passed("the z-buffer keeps the nearest triangle of each pixel, and the first of two that are as near");
}

void test_coverage(void) {
    cover_by_hand();
    weigh_by_hand();
    compare_with_every_pixel();
    cover_once();
    share_a_corner();
    hide_by_depth();
}
