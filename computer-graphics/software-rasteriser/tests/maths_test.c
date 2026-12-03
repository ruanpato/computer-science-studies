// Vectors, matrices, the functions of numbers.c and the colours, against values worked out by hand and
// against libm.
#include "check.h"
#include "image.h"
#include "lighting.h"
#include "numbers.h"

static void check_matrix(mat4 value, mat4 expected) {
    for (int row = 0; row < 4; row++) {
        for (int column = 0; column < 4; column++) {
            CHECK_NEAR(value.at[row][column], expected.at[row][column], 1e-12);
        }
    }
}

static void compare_with_libm(void) {
    for (int i = -4000; i <= 4000; i++) {
        double degrees = i * 0.37;
        // The angle in radians, up to 26, is rounded before libm sees it.
        CHECK_NEAR(sine(degrees), sin(degrees * PI / 180), 5e-15);
        CHECK_NEAR(cosine(degrees), cos(degrees * PI / 180), 5e-15);
    }
    for (int i = 0; i <= 1000; i++) {
        CHECK_NEAR(fifth_root(i / 1000.0), pow(i / 1000.0, 0.2), 1e-15);
        CHECK_NEAR(power(i / 1000.0, 37), pow(i / 1000.0, 37), 1e-14);
    }
    CHECK(sine(0) == 0 && sine(90) == 1 && sine(180) == 0 && sine(270) == -1 && sine(-90) == -1 &&
          sine(36090) == 1);
    CHECK(cosine(0) == 1 && cosine(90) == 0 && cosine(180) == -1 && cosine(360) == 1);
    passed("the sine, the cosine, the powers and the fifth root agree with libm, and the right angles are "
           "exact");
}

static void transform_by_hand(void) {
    // A point at (1, 0, 0) is stretched to (2, 0, 0), turned a quarter about y to (0, 0, -2) and moved.
    mat4 moved = translation((vec3){10, 20, 30}), turned = rotation((vec3){0, 90, 0}),
         stretched = scaling((vec3){2, 3, 4});
    mat4 part = matrix_product(&turned, &stretched), model = matrix_product(&moved, &part);
    CHECK_VECTOR(transform_point(&model, (vec3){1, 0, 0}), ((vec3){10, 20, 28}), 1e-12);
    CHECK_VECTOR(transform_direction(&model, (vec3){1, 0, 0}), ((vec3){0, 0, -2}), 1e-12);
    // Rx Ry Rz: z is turned about first. x goes to y, stays there with the turn about y, and goes to z about
    // x.
    mat4 three = rotation((vec3){90, 90, 90});
    CHECK_VECTOR(transform_point(&three, (vec3){1, 0, 0}), ((vec3){0, 0, 1}), 1e-12);
    passed("a model matrix stretches first, then turns and then moves, and a direction does not move");

    mat4 inverse, product;
    CHECK(invert_affine(&model, &inverse));
    product = matrix_product(&model, &inverse);
    check_matrix(product, identity());
    mat4 flat = scaling((vec3){1, 0, 1});
    CHECK(!invert_affine(&flat, &inverse));
    passed("a matrix times its inverse is the identity, and a matrix that flattens has no inverse");

    // A slope of 45 degrees that is stretched to twice its width: the surface goes along (2, -1, 0), so (1,
    // 2, 0) is perpendicular to it. The matrix of the points would give (2, 1, 0).
    mat4 wide = scaling((vec3){2, 1, 1});
    invert_affine(&wide, &inverse);
    CHECK_VECTOR(normalize(transform_normal(&inverse, (vec3){1, 1, 0})), normalize((vec3){1, 2, 0}), 1e-12);
    // Turned and stretched: the normal of a triangle is the cross product of its sides before and after.
    vec3 one = {0.3, -0.2, 0.9}, other = {-0.5, 0.7, 0.1};
    invert_affine(&model, &inverse);
    CHECK_VECTOR(normalize(transform_normal(&inverse, cross(one, other))),
                 normalize(cross(transform_direction(&model, one), transform_direction(&model, other))),
                 1e-12);
    passed("a normal stays perpendicular to a surface that is stretched");
}

static void view_by_hand(void) {
    // From (0, 0, 5) to the origin: only the distance changes. From (5, 0, 0): what was z is now to the left.
    mat4 front = look_at((vec3){0, 0, 5}, (vec3){0, 0, 0}, (vec3){0, 1, 0});
    check_matrix(front, (mat4){{{1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, -5}, {0, 0, 0, 1}}});
    mat4 side = look_at((vec3){5, 0, 0}, (vec3){0, 0, 0}, (vec3){0, 1, 0});
    check_matrix(side, (mat4){{{0, 0, -1, 0}, {0, 1, 0, 0}, {1, 0, 0, -5}, {0, 0, 0, 1}}});
    passed("the view matrix puts the eye at the origin and the target on -z");

    // 90 degrees, twice as wide as high, from 1 to 3: the zoom is 1, (1 + 3) / (1 - 3) is -2 and 2 * 1 * 3 /
    // (1 - 3) is -3.
    mat4 projection = perspective(90, 2, 1, 3);
    check_matrix(projection, (mat4){{{0.5, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, -2, -3}, {0, 0, -1, 0}}});
    vec4 near = transform(&projection, (vec4){2, 1, -1, 1}); // the corner of the near plane
    CHECK(near.w == 1 && near.x / near.w == 1 && near.y / near.w == 1 && near.z / near.w == -1);
    vec4 middle =
        transform(&projection, (vec4){0, 0, -2, 1}); // half way: 1 / w is not half way between 1 and 1/3
    CHECK_NEAR(middle.z / middle.w, 0.5, 1e-12);
    vec4 far = transform(&projection, (vec4){6, -3, -3, 1});
    CHECK_NEAR(far.x / far.w, 1, 1e-12);
    CHECK_NEAR(far.y / far.w, -1, 1e-12);
    CHECK_NEAR(far.z / far.w, 1, 1e-12);
    passed("the projection takes the view to the cube from -1 to 1, with the values worked out by hand");
}

static void convert_colors(void) {
    double steps[256];
    srgb_steps(steps);
    for (int level = 0; level < 256; level++) {
        double value = level / 255.0,
               light = value <= 0.04045 ? value / 12.92 : pow((value + 0.055) / 1.055, 2.4);
        CHECK_NEAR(linear_from_srgb(value), light, 1e-15);
        CHECK(srgb_level(steps, light) == level);
    }
    for (int i = 0; i <= 100000; i++) {
        double light = i / 100000.0;
        double value = light <= 0.0031308 ? 12.92 * light : 1.055 * pow(light, 1 / 2.4) - 0.055;
        double exact = 255 * value;
        CHECK(fabs(srgb_level(steps, light) - exact) <= 0.5 + 1e-3);
    }
    CHECK(srgb_level(steps, -1) == 0 && srgb_level(steps, 7) == 255);
    vec3 orange;
    CHECK(read_color("#ff8000", &orange) && orange.x == 1 && orange.z == 0);
    CHECK_NEAR(orange.y, 0.2158605, 1e-7);
    CHECK(!read_color("ff8000", &orange) && !read_color("#ff80", &orange) && !read_color("#ff80zz", &orange));
    passed("the colours go from sRGB to linear light and back as the formulas with pow say");

    // Half of the pixels are white and half are black: half of the light, which is the level 188 and not 128.
    image large = create_image(2, 2);
    large.pixels[0] = large.pixels[3] = (vec3){1, 1, 1};
    image small = shrink(&large, 2);
    CHECK(small.width == 1 && small.height == 1 && srgb_level(steps, small.pixels[0].x) == 188);
    free_image(&large);
    free_image(&small);
    passed("the samples of a pixel are mixed in linear light: half white and half black is the level 188 of "
           "255");
}

static void light_by_hand(void) {
    // The surface faces up, the light comes from 60 degrees away from the normal and the eye is at the mirror
    // direction.
    vec3 up = {0, 1, 0}, to_light = {sine(60), 0.5, 0}, mirror = {-sine(60), 0.5, 0};
    light sun = {true, to_light, {0.8, 0.4, 0.2}};
    scene world = {.sky = {0.3, 0.3, 0.3}, .ground = {0.1, 0.1, 0.1}, .lights = &sun, .light_count = 1};
    received sum = light_surface(&world, (vec3){0, 0, 0}, up, mirror, 10);
    CHECK_VECTOR(sum.ambient, ((vec3){0.3, 0.3, 0.3}), 1e-12);
    CHECK_VECTOR(sum.diffuse, ((vec3){0.4, 0.2, 0.1}), 1e-12);   // half of the light: cos 60 = 0.5
    CHECK_VECTOR(sum.highlight, ((vec3){0.8, 0.4, 0.2}), 1e-12); // all of it
    vec3 leaves = surface_light(&sum, (vec3){1, 0.5, 0}, (vec3){0.5, 0.5, 0.5});
    CHECK_VECTOR(leaves, ((vec3){0.3 + 0.4 + 0.4, 0.5 * (0.3 + 0.2) + 0.2, 0.1}), 1e-12);
    // With the eye straight above, 60 degrees from the mirror direction, the highlight is 0.5^10 of that.
    sum = light_surface(&world, (vec3){0, 0, 0}, up, up, 10);
    CHECK_VECTOR(sum.highlight, scale((vec3){0.8, 0.4, 0.2}, 1.0 / 1024), 1e-12);
    // A surface that faces down gets the light of the ground and nothing of the sun.
    sum = light_surface(&world, (vec3){0, 0, 0}, (vec3){0, -1, 0}, up, 10);
    CHECK_VECTOR(sum.ambient, ((vec3){0.1, 0.1, 0.1}), 1e-12);
    CHECK(length(sum.diffuse) == 0 && length(sum.highlight) == 0);
    passed("Phong lighting gives the ambient, diffuse and specular values worked out by hand");

    light lamp = {false, {0, 2, 0}, {1, 1, 1}};
    world.lights = &lamp;
    sum = light_surface(&world, (vec3){0, 0, 0}, up, up, 1);
    CHECK_VECTOR(sum.diffuse, ((vec3){0.25, 0.25, 0.25}), 1e-12);
    sum = light_surface(&world, lamp.at, up, up, 1);
    CHECK(length(sum.diffuse) == 0);
    passed("a lamp at 2 metres gives a quarter of its light, and a surface in the same place gets none");
}

void test_maths(void) {
    compare_with_libm();
    transform_by_hand();
    view_by_hand();
    convert_colors();
    light_by_hand();
}
