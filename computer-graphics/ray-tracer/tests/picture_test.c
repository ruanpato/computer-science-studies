// Whole pictures, against the rasteriser and against themselves.
#include "check.h"
#include "compare.h"
#include "pipeline.h"
#include "tracer.h"

static bool load(const char *path, scene *world) {
    error problem;
    bool loaded = load_scene(world, path, &problem);
    CHECK(loaded);
    if (!loaded) {
        printf("%s\n", problem.text);
    }
    return loaded;
}

static const char *const SCENES[] = {"../software-rasteriser/scenes/marbles.scene",
                                     "../software-rasteriser/scenes/bus-stop.scene",
                                     "../software-rasteriser/scenes/bus-arrives.scene",
                                     "scenes/mirage.scene",
                                     "scenes/glass.scene",
                                     "scenes/two-mirrors.scene"};
enum { SCENE_COUNT = sizeof SCENES / sizeof SCENES[0], WIDTH = 320, HEIGHT = 200 };

static void draw_what_the_rasteriser_draws(void) {
    for (int i = 0; i < SCENE_COUNT; i++) {
        scene world;
        if (!load(SCENES[i], &world)) {
            return;
        }
        const settings plain = {.width = WIDTH, .height = HEIGHT};
        image expected = render(&world, &plain, NULL);
        const tracing how = {
            .width = WIDTH, .height = HEIGHT, .samples = 1, .threads = 4, .no_shadows = true};
        tree shapes = build_tree(&world, true);
        ray_counts counts;
        image picture = trace(&shapes, &how, &counts);
        image_difference difference = compare_images(&expected, &picture);
        if (difference.pixels > WIDTH * HEIGHT / 1000) {
            printf("%s: %d pixels differ\n", SCENES[i], difference.pixels);
        }
        CHECK(difference.pixels <= WIDTH * HEIGHT / 1000);
        free_image(&picture);
        free_image(&expected);
        free_tree(&shapes);
        free_scene(&world);
    }
    passed("with the same triangles and no shadows, rays draw the pictures of the rasteriser, all but 1 "
           "pixel in 1,000");
}

static void agree_with_any_number_of_threads(void) {
    static const int THREADS[] = {1, 2, 3, 8, 32};
    for (int i = 3; i < SCENE_COUNT; i++) {
        scene world;
        if (!load(SCENES[i], &world)) {
            return;
        }
        tree shapes = build_tree(&world, false);
        tracing how = {.width = 96, .height = 60, .samples = 2, .bounces = 5};
        image first = {0};
        ray_counts expected = {0};
        for (size_t j = 0; j < sizeof THREADS / sizeof THREADS[0]; j++) {
            how.threads = THREADS[j];
            ray_counts counts;
            image picture = trace(&shapes, &how, &counts);
            if (j == 0) {
                first = picture;
                expected = counts;
                for (int k = 0; k < how.width * how.height; k++) {
                    vec3 light = picture.pixels[k];
                    CHECK(light.x >= 0 && light.y >= 0 && light.z >= 0 &&
                          isfinite(light.x + light.y + light.z));
                }
                continue;
            }
            CHECK(memcmp(first.pixels, picture.pixels, sizeof(vec3) * (size_t)(how.width * how.height)) == 0);
            CHECK(memcmp(&expected, &counts, sizeof counts) == 0);
            free_image(&picture);
        }
        free_image(&first);
        free_tree(&shapes);
        free_scene(&world);
    }
    passed("1, 2, 3, 8 and 32 threads draw the same picture to the last bit, with the same number of rays");
}

void test_pictures(void) {
    draw_what_the_rasteriser_draws();
    agree_with_any_number_of_threads();
}
