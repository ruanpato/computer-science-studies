// Shadows, mirrors, glass and samples against values worked out by hand.
#include "check.h"
#include "tracer.h"

static double between(double least, double most) {
    return least + (most - least) * random_share();
}

// A scene with its tree, with the exact shapes or with triangles.
typedef struct {
    scene world;
    tree shapes;
} setting;

static setting prepare(const char *text, bool triangles) {
    setting made;
    error problem;
    if (!load_scene(&made.world, write_file(0, "test.scene", text), &problem)) {
        printf("%s\n", problem.text);
        exit(1);
    }
    made.shapes = build_tree(&made.world, triangles);
    return made;
}

// The tree knows its scene by the address, and `prepare` returned a copy.
static const tree *shapes_of(setting *made) {
    made->shapes.world = &made->world;
    return &made->shapes;
}

static void dismiss(setting *made) {
    free_tree(&made->shapes);
    free_scene(&made->world);
}

static void aim_the_camera(void) {
    setting made = prepare("camera 3 2 5  -1 0.5 -2  40\nsphere 1 color #ffffff\n", false);
    camera from = camera_of(&made.world, 1.6);
    ray ahead = camera_ray(&from, 0.5, 0.5);
    CHECK_VECTOR(normalize(subtract(made.world.target, made.world.eye)), ahead.direction, 1e-15);
    // The matrices of the rasteriser put the points of a ray where the ray came from.
    mat4 view = look_at(made.world.eye, made.world.target, (vec3){0, 1, 0}),
         projection = perspective(40, 1.6, 0.1, 200), both = matrix_product(&projection, &view);
    for (int i = 0; i < 1000; i++) {
        double x = random_share(), y = random_share(), t = between(0.1, 100);
        ray way = camera_ray(&from, x, y);
        vec3 point = point_on(&way, t);
        vec4 clip = transform(&both, (vec4){point.x, point.y, point.z, 1});
        CHECK_NEAR(clip.w, t, 1e-12 * (1 + t)); // t is the distance to the plane of the eye
        CHECK_NEAR((clip.x / clip.w + 1) / 2, x, 1e-13);
        CHECK_NEAR((1 - clip.y / clip.w) / 2, y, 1e-13);
    }
    dismiss(&made);
    passed("the ray of a point of the picture goes through the points that the rasteriser puts there");
}

// The same plane as an exact shape and as two triangles, and a sphere against a fine mesh.
static void describe_surfaces(void) {
    const char *const text = "plane 4 2 repeat 3 at 1 2 3 turn 30 40 50 color #ffffff\n"
                             "sphere 1 at 6 2 3 turn 30 40 50 stretch 1 2 3 detail 512 512 color #ffffff\n";
    setting exact = prepare(text, false), meshes = prepare(text, true);
    ray_counts counts = {0};
    int planes = 0, spheres = 0;
    for (int i = 0; i < 2000; i++) {
        vec3 origin = {between(-9, 15), between(-8, 12), between(-7, 13)},
             at = {i % 2 ? 6 : 1, 2 + between(-1, 1), 3 + between(-1, 1)};
        ray way = {origin, subtract(at, origin)};
        hit one, other;
        bool met = find_first(shapes_of(&exact), &way, 0, HUGE_VAL, ALL_SHAPES, &one, &counts);
        if (!met || !find_first(shapes_of(&meshes), &way, 0, HUGE_VAL, ALL_SHAPES, &other, &counts) ||
            one.of->object != other.of->object) {
            continue;
        }
        surface round = surface_at(&exact.shapes, &way, &one),
                flat = surface_at(&meshes.shapes, &way, &other);
        CHECK(round.inside == flat.inside && dot(round.side, way.direction) <= 0);
        CHECK_NEAR(length(round.normal), 1, 1e-15);
        if (one.of->object == 0) {
            planes++;
            CHECK_VECTOR(round.position, flat.position, 1e-13);
            CHECK_VECTOR(round.normal, flat.normal, 1e-14);
            CHECK_NEAR(round.uv.u, flat.uv.u, 1e-13);
            CHECK_NEAR(round.uv.v, flat.uv.v, 1e-13);
        } else if (fabs(dot(round.side, normalize(way.direction))) > 0.2) {
            spheres++;
            CHECK_VECTOR(round.position, flat.position, 2e-3);
            CHECK_VECTOR(round.normal, flat.normal, 4e-3);
        }
    }
    CHECK(planes > 200 && spheres > 500);
    dismiss(&exact);
    dismiss(&meshes);
    passed(
        "exact planes and spheres have the points, the normals and the texture coordinates of their meshes");
}

// How much light of the first light of the scene gets to a point of the ground.
static vec3 light_on_the_ground(setting *made, const tracing *how, double x, double z) {
    ray_counts counts = {0};
    surface ground = {.position = {x, 0, z}, .normal = {0, 1, 0}, .side = {0, 1, 0}};
    beam from = light_at(&made->world.lights[0], ground.position);
    return light_that_arrives(shapes_of(made), how, &ground, &from, &counts);
}

static void cast_shadows(void) {
    const tracing how = {0};
    // Under a sun that is right above, the shadow of a sphere is as wide as the sphere.
    setting sun = prepare("sun 0 1 0 #ffffff 1\nsphere 1 at 0 3 0 color #ffffff\n", false);
    CHECK(light_on_the_ground(&sun, &how, 0.999, 0).x == 0 &&
          light_on_the_ground(&sun, &how, 1.001, 0).x == 1);
    const tracing bright = {.no_shadows = true};
    CHECK(light_on_the_ground(&sun, &bright, 0, 0).x == 1);
    dismiss(&sun);
    // From a lamp 3 metres above its middle, the sphere has a half angle with the sine 1/3 and the tangent
    // 1/sqrt(8). On the ground, 6 metres down, the shadow ends at 6/sqrt(8) = 2.1213.
    setting lamp = prepare("lamp 0 6 0 #ffffff 1\nsphere 1 at 0 3 0 color #ffffff\n", false);
    CHECK(light_on_the_ground(&lamp, &how, 2.121, 0).x == 0 &&
          light_on_the_ground(&lamp, &how, 0, 2.122).x == 1);
    dismiss(&lamp);
    // What is behind the lamp does not cast a shadow here.
    setting below = prepare("lamp 0 1.5 0 #ffffff 1\nsphere 1 at 0 3 0 color #ffffff\n", false);
    CHECK(light_on_the_ground(&below, &how, 0.1, 0).x == 1);
    dismiss(&below);
    // The light of a sun below the ground does not come through it, although nothing else is in the way.
    setting night = prepare("sun 0 -1 0 #ffffff 1\nsphere 1 at 0 3 0 color #ffffff\n", false);
    CHECK(light_on_the_ground(&night, &how, 5, 0).x == 0);
    dismiss(&night);
    // Light goes into a sphere of glass and out of it, and each time the colour #bc0000, 0.5029 of the red
    // light, is multiplied: 0.2529 is left.
    setting glass = prepare(
        "sun 0 1 0 #ffffff 1\nmaterial red #bc0000 glass 1.5\nsphere 1 at 0 3 0 material red\n", false);
    vec3 share = light_on_the_ground(&glass, &how, 0.5, 0);
    CHECK_VECTOR(share, ((vec3){0.2529, 0, 0}), 1e-4);
    CHECK(light_on_the_ground(&glass, &how, 1.5, 0).y == 1);
    dismiss(&glass);
    passed("the shadows of a sphere under a sun and under a lamp end where they should by hand, and glass "
           "colours them");
}

// The points where the camera sees a sphere and the ground, with a light that nothing but the surface itself
// can hide. Each of them has to have all of it.
static void start_outside(void) {
    setting made = prepare("camera 4 3 7  0 1 0  40\nsun 4 9 7 #ffffff 1\nplane 400 400 color #ffffff\n"
                           "sphere 1 at 0 1 0 stretch 1 1.5 0.8 turn 20 30 40 color #ffffff\n"
                           "sphere 60 at 90 40 -300 color #ffffff\n",
                           false);
    const tracing how = {0}, wrong = {.no_offset = true};
    camera from = camera_of(&made.world, 1);
    ray_counts counts = {0};
    int lit = 0, dark = 0, dark_without = 0;
    for (int i = 0; i < 40000; i++) {
        ray way = camera_ray(&from, random_share(), random_share());
        hit found;
        if (!find_first(shapes_of(&made), &way, 0, HUGE_VAL, ALL_SHAPES, &found, &counts)) {
            continue;
        }
        surface at = surface_at(&made.shapes, &way, &found);
        beam sun = light_at(&made.world.lights[0], at.position);
        // The sun is behind the camera and higher, so the shadows fall behind the sphere. Leave out where
        // they are.
        bool in_front = found.of->object != 0 || dot(at.position, (vec3){4, 0, 7}) > 2 * 8.1;
        if (dot(at.side, sun.direction) > 0 && in_front) {
            lit++;
            dark += light_that_arrives(&made.shapes, &how, &at, &sun, &counts).x == 0;
            dark_without += light_that_arrives(&made.shapes, &wrong, &at, &sun, &counts).x == 0;
        }
    }
    CHECK(lit > 10000 && dark == 0 && dark_without > lit / 10);
    dismiss(&made);
    // The way out is short: a tenth of a millimetre from where a ball of 1 metre touches the ground, where 5
    // billionths of a metre are free above it, it is dark.
    setting ball = prepare("sun 0 1 0 #ffffff 1\nsphere 1 at 0 1 0 color #ffffff\n", false);
    for (int i = 0; i < 360; i += 7) {
        CHECK(light_on_the_ground(&ball, &how, 1e-4 * cos(i), 1e-4 * sin(i)).x == 0);
    }
    dismiss(&ball);
    passed("no surface casts a shadow on itself; without the small step out, more than a tenth of the points "
           "do");
}

static vec3 seen(setting *made, int bounces, ray way, ray_counts *counts) {
    const tracing how = {.bounces = bounces};
    *counts = (ray_counts){0};
    return follow(shapes_of(made), &how, &way, 0, HUGE_VAL, bounces, counts);
}

static void reflect_to_the_limit(void) {
    ray_counts counts;
    // A mirror of 1/4 that is white, under an ambient light of 1, with nothing to show but black.
    setting one =
        prepare("ambient #ffffff #ffffff 1\nmaterial m #ffffff mirror 0.25\nplane 4 4 material m\n", false);
    ray down = {{0, 1, 0}, {0.1, -1, 0}};
    CHECK_NEAR(seen(&one, 0, down, &counts).x, 1, 1e-15);
    CHECK(counts.reflected == 0);
    CHECK_NEAR(seen(&one, 3, down, &counts).x, 0.75, 1e-15);
    CHECK(counts.reflected == 1);
    dismiss(&one);
    // A white half mirror on the ground and a black one above it, face to face. The ray goes between them
    // until the limit, where a mirror shows its own colour: 1; 1/2 + 1/2 * 0; 1/2 + 1/4 * 1; 1/2 + 1/4 (1/2 +
    // 1/2 * 0); ...
    setting two = prepare("ambient #ffffff #ffffff 1\nmaterial white #ffffff mirror 0.5\n"
                          "material black #000000 mirror 0.5\nplane 4 4 material white\n"
                          "plane 4 4 at 0 2 0 turn 180 0 0 material black\n",
                          false);
    const double expected[] = {1, 0.5, 0.75, 0.625, 0.6875};
    for (int bounces = 0; bounces < 5; bounces++) {
        CHECK_NEAR(seen(&two, bounces, (ray){{0, 1, 0}, {0.01, -1, 0}}, &counts).x, expected[bounces], 1e-15);
        CHECK(counts.reflected == bounces);
    }
    dismiss(&two);
    // A mirror at 45 degrees shows what is above to who looks from the side.
    setting slanted = prepare("ambient #ffffff #ffffff 1\nmaterial m #000000 mirror 1\n"
                              "plane 2 2 turn 0 0 45 material m\nsphere 1 at -0.2 8 0 color #00ff00\n",
                              false);
    CHECK_VECTOR(seen(&slanted, 1, (ray){{-5, 0.2, 0}, {1, 0, 0}}, &counts), ((vec3){0, 1, 0}), 1e-15);
    dismiss(&slanted);
    // A ball of few triangles with smooth normals. What it reflects goes away from it, also near its outline,
    // where the mirror direction of a smooth normal can point into the triangle.
    setting cut =
        prepare("background #ffffff\nmaterial m #000000 mirror 1\nsphere 1 detail 8 4 material m\n", true);
    for (int i = 0; i < 20000; i++) {
        ray past = {{0, 0, 5}, {between(-0.2, 0.2), between(-0.2, 0.2), -1}};
        CHECK(seen(&cut, 1, past, &counts).x == 1);
    }
    dismiss(&cut);
    passed("mirrors mix and stop as worked out by hand: each bounce is one ray, and at the limit a mirror "
           "has its own "
           "colour");
}

static void bend_light(void) {
    vec3 refracted, up = {0, 1, 0};
    // From air to glass at 30 degrees: 1 * 1/2 = 1.5 * 1/3.
    vec3 direction = {0.5, -sqrt(0.75), 0};
    CHECK(refract_ray(direction, up, 1 / 1.5, &refracted));
    CHECK_VECTOR(refracted, ((vec3){1.0 / 3, -sqrt(8) / 3, 0}), 1e-15);
    // And back: the other way through the same surface.
    vec3 back = scale(refracted, -1), out;
    CHECK(refract_ray(back, scale(up, -1), 1.5, &out));
    CHECK_VECTOR(out, scale(direction, -1), 1e-15);
    // From inside nothing gets out beyond the angle with the sine 2/3, 41.81 degrees.
    vec3 steep = {0.6666, -sqrt(1 - 0.6666 * 0.6666), 0}, flat = {0.6667, -sqrt(1 - 0.6667 * 0.6667), 0};
    CHECK(refract_ray(steep, up, 1.5, &refracted) && !refract_ray(flat, up, 1.5, &refracted));
    // Straight on, glass reflects ((1.5 - 1) / (1.5 + 1))^2 = 0.04, from both sides.
    CHECK_NEAR(reflected_share(1, 1, 1 / 1.5), 0.04, 1e-15);
    CHECK_NEAR(reflected_share(1, 1, 1.5), 0.04, 1e-15);
    // At the angle of Brewster, with the tangent 1.5, one polarisation is not reflected, and of the other one
    // it is (5/13)^2. The two cosines are 2/sqrt(13) and 3/sqrt(13).
    CHECK_NEAR(reflected_share(2 / sqrt(13), 3 / sqrt(13), 1 / 1.5), 25.0 / 169 / 2, 1e-15);
    CHECK_NEAR(reflected_share(1e-9, sqrt(1 - 1 / 2.25), 1 / 1.5), 1,
               1e-7); // along the surface it is a mirror
    passed(
        "light bends by the law of Snell and is reflected by the equations of Fresnel, worked out by hand");
}

static void look_through_glass(void) {
    ray_counts counts;
    // A pane of 1 metre, and a ray at 45 degrees into it. Inside, the sine is sqrt(1/2) / 1.5 and the tangent
    // 0.53452, so it comes out there, goes on in the direction that it had, and meets the small sphere. Of
    // the light, 0.0502 is reflected at each of the two surfaces.
    setting made =
        prepare("ambient #ffffff #ffffff 1\nmaterial glass #ffffff glass 1.5\n"
                "box 8 8 1 at 0 0 -0.5 material glass\nsphere 0.01 at 2.53452 0 -3 color #ffffff\n",
                false);
    ray way = {{-2, 0, 2}, {1, 0, -1}};
    CHECK_NEAR(seen(&made, 8, way, &counts).x, 0.94976 * 0.94976, 1e-4);
    // With 2 bounces, what is reflected at the second surface meets the limit at the next one, which has its
    // own colour, white: 0.94976 (0.94976 * 1 + 0.0502 * 1).
    CHECK_NEAR(seen(&made, 2, way, &counts).x, 0.94976, 1e-4);
    ray straight = {{-2 - 0.46548, 0, 2}, {1, 0, -1}}; // it would meet the sphere without the glass
    CHECK(seen(&made, 8, straight, &counts).x < 0.01);
    dismiss(&made);
    // Straight into a ball and out of it, with a colour that leaves 0.5029 of the red light at each surface.
    setting red =
        prepare("background #ffffff\nmaterial red #bc0000 glass 1.5\nsphere 1 material red\n", false);
    // 0.96 * 0.5029 goes in, and as much of it out at once: 0.2331. What goes to and fro inside adds
    // 0.5029^2 0.96^2 (0.04^2 + ...) = 0.0004, and the first surface reflects 0.04 of the white background.
    ray middle = {{0, 0, 5}, {0, 0, -1}};
    CHECK_NEAR(seen(&red, 2, middle, &counts).y, 0.04, 1e-12);
    CHECK_NEAR(seen(&red, 16, middle, &counts).x, 0.2331 + 0.0004 + 0.04 + 0.04 * 0.2331, 2e-3);
    dismiss(&red);
    passed("a pane of glass moves a ray to the side as far as it should, and glass keeps its share of each "
           "colour");
}

static void mix_samples(void) {
    // A white wall that covers the left half of the picture, or a quarter of it.
    const char *const half = "camera 0 0 5  0 0 0  40\nambient #ffffff #ffffff 1\n"
                             "plane 20 20 at -10 0 0 turn 90 0 0 color #ffffff\n",
                      *const quarter = "camera 0 0 5  0 0 0  40\nambient #ffffff #ffffff 1\n"
                                       "plane 20 20 at -10 10 0 turn 90 0 0 color #ffffff\n";
    for (int samples = 2; samples <= 8; samples += 2) {
        setting one = prepare(half, false), other = prepare(quarter, false);
        tracing how = {.width = 1, .height = 1, .samples = samples, .threads = 1};
        ray_counts counts;
        image picture = trace(shapes_of(&one), &how, &counts);
        CHECK(picture.pixels[0].x == 0.5 && counts.camera == samples * samples);
        free_image(&picture);
        picture = trace(shapes_of(&other), &how, &counts);
        CHECK(picture.pixels[0].x == 0.25);
        free_image(&picture);
        dismiss(&one);
        dismiss(&other);
    }
    passed("a pixel that is half white has half the light with 4, 16, 36 or 64 samples, and one quarter a "
           "quarter");
}

// The example of computer-graphics/notes/ray-tracing.md.
static void follow_one_ray(void) {
    setting made = prepare("include ../../scenes/one-ray.scene\n", false);
    const tree *shapes = shapes_of(&made);
    camera from = camera_of(&made.world, 1);
    ray way = camera_ray(&from, 0.5, 0.5);
    ray_counts counts = {0};
    hit found;
    CHECK(find_first(shapes, &way, 0, HUGE_VAL, ALL_SHAPES, &found, &counts));
    CHECK_NEAR(found.t, 4, 1e-14);
    surface ball = surface_at(shapes, &way, &found);
    CHECK_VECTOR(ball.position, ((vec3){0, 0.4, 0.8}), 1e-14);
    CHECK_VECTOR(ball.normal, ((vec3){0, -0.6, 0.8}), 1e-14);
    ray reflected = {outside_of(ball.position, ball.side), reflect((vec3){0, 0, 1}, ball.normal)};
    CHECK_VECTOR(reflected.direction, ((vec3){0, -0.96, 0.28}), 1e-14);
    CHECK(find_first(shapes, &reflected, 0, HUGE_VAL, ALL_SHAPES, &found, &counts));
    CHECK_VECTOR(surface_at(shapes, &reflected, &found).position, ((vec3){0, 0, 11.0 / 12}), 1e-7);
    tracing how = {.bounces = 1};
    CHECK_NEAR(follow(shapes, &how, &way, 0, HUGE_VAL, 1, &counts).x, 0.1, 1e-14);
    how.no_shadows = true;
    CHECK_NEAR(follow(shapes, &how, &way, 0, HUGE_VAL, 1, &counts).x, 0.42, 1e-14);
    double steps[256];
    srgb_steps(steps);
    CHECK(srgb_level(steps, 0.1) == 89 && srgb_level(steps, 0.42) == 173);
    dismiss(&made);
    passed("the ray of the note on ray tracing goes from the ball to the ground, with the numbers that the "
           "note has");
}

void test_light(void) {
    aim_the_camera();
    describe_surfaces();
    cast_shadows();
    start_outside();
    reflect_to_the_limit();
    bend_light();
    look_through_glass();
    mix_samples();
    follow_one_ray();
}
