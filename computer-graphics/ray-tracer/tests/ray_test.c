// One ray and one shape at a time, with the crossings worked out by hand.
#include "check.h"
#include "ray.h"

static void cross_spheres(void) {
    double t[2];
    // From 5 metres away through the middle of a sphere of 1 metre: in at 4, out at 6.
    ray through = {{0, 0, 5}, {0, 0, -1}};
    CHECK(hit_sphere(&through, 1, t) && t[0] == 4 && t[1] == 6);
    // t counts in directions: with one that is twice as long, half the numbers and the same points.
    ray longer = {{0, 0, 5}, {0, 0, -2}};
    CHECK(hit_sphere(&longer, 1, t) && t[0] == 2 && t[1] == 3);
    // 0.6 beside the middle the sphere is 0.8 deep on each side: 0.6^2 + 0.8^2 = 1.
    ray beside = {{0.6, 0, 5}, {0, 0, -1}};
    CHECK(hit_sphere(&beside, 1, t));
    CHECK_NEAR(t[0], 4.2, 1e-15);
    CHECK_NEAR(t[1], 5.8, 1e-15);
    // It touches the sphere at (1, 0, 0), and passes it a little further out.
    ray tangent = {{1, 0, 5}, {0, 0, -1}}, past = {{1.000001, 0, 5}, {0, 0, -1}};
    CHECK(hit_sphere(&tangent, 1, t) && t[0] == 5 && t[1] == 5);
    CHECK(!hit_sphere(&past, 1, t));
    // From the middle the sphere is 1 away in front, and 1 away behind.
    ray inside = {{0, 0, 0}, {0, 1, 0}};
    CHECK(hit_sphere(&inside, 1, t) && t[0] == -1 && t[1] == 1);
    // A sphere behind the ray is on its line, at negative distances.
    ray away = {{0, 0, 5}, {0, 0, 1}};
    CHECK(hit_sphere(&away, 1, t) && t[0] == -6 && t[1] == -4);
    // Along (3, 0, -4) / 5 from (-3, 0, 4): the middle is 5 away.
    ray slanted = {{-3, 0, 4}, {0.6, 0, -0.8}};
    CHECK(hit_sphere(&slanted, 2, t));
    CHECK_NEAR(t[0], 3, 1e-15);
    CHECK_NEAR(t[1], 7, 1e-15);
    passed("a ray crosses a sphere where it should by hand: through it, beside its middle, from inside, or "
           "not at "
           "all");
}

static void cross_far_spheres(void) {
    // A marble of 1 centimetre, 100 kilometres away. The crossings are 0.02 apart, and 1e-11 of their
    // distance is all that the numbers can keep.
    double t[2];
    ray far = {{0, 0, 1e5}, {0, 0, -1}};
    CHECK(hit_sphere(&far, 0.01, t));
    CHECK_NEAR(t[0], 1e5 - 0.01, 2e-11);
    CHECK_NEAR(t[1], 1e5 + 0.01, 2e-11);
    for (int i = 0; i < 10000; i++) {
        double height = 0.0099 * (2 * random_share() - 1), depth = sqrt(0.01 * 0.01 - height * height);
        ray way = {{0, height, 1e5}, {0, 0, -1}};
        CHECK(hit_sphere(&way, 0.01, t));
        CHECK_NEAR(t[1] - t[0], 2 * depth, 1e-10);
    }
    passed("a marble 100 kilometres away keeps its roundness");
}

static void cross_the_plane(void) {
    double t;
    // From 2 metres above, going down as fast as forwards, the ground is 2 metres ahead.
    ray down = {{0, 2, 0}, {1, -1, 0}};
    CHECK(hit_plane(&down, &t) && t == 2);
    CHECK_VECTOR(point_on(&down, t), ((vec3){2, 0, 0}), 0);
    ray up = {{0, 2, 0}, {1, 1, 0}}, level = {{0, 2, 0}, {1, 0, 0}}, below = {{3, -6, 1}, {0, 4, 0}};
    CHECK(hit_plane(&up, &t) && t == -2); // behind the ray
    CHECK(!hit_plane(&level, &t));
    CHECK(hit_plane(&below, &t) && t == 1.5);
    passed("a ray crosses the plane where it should by hand, and never when it is parallel");
}

static void cross_a_triangle(void) {
    const vec3 corners[3] = {{0, 0, 0}, {4, 0, 0}, {0, 4, 0}};
    double t;
    vec3 weights;
    // At (1, 2) the triangle has 1/4 of its corner b, 2/4 of c and the rest, 1/4, of a.
    ray front = {{1, 2, 5}, {0, 0, -2}};
    CHECK(hit_triangle(&front, corners, &t, &weights));
    CHECK_NEAR(t, 2.5, 1e-15);
    CHECK_VECTOR(weights, ((vec3){0.25, 0.25, 0.5}), 1e-15);
    ray behind = {{1, 2, -5}, {0, 0, 1}};
    CHECK(hit_triangle(&behind, corners, &t, &weights) && t == 5);
    CHECK_VECTOR(weights, ((vec3){0.25, 0.25, 0.5}), 1e-15);
    ray outside = {{3, 2, 5}, {0, 0, -1}}, in_its_plane = {{-1, 1, 0}, {1, 0, 0}};
    CHECK(!hit_triangle(&outside, corners, &t, &weights));
    CHECK(!hit_triangle(&in_its_plane, corners, &t, &weights));
    // The sides and the corners belong to it.
    ray side = {{2, 2, 5}, {0, 0, -1}}, corner = {{4, 0, 5}, {0, 0, -1}};
    CHECK(hit_triangle(&side, corners, &t, &weights) && weights.x == 0);
    CHECK(hit_triangle(&corner, corners, &t, &weights) && weights.y == 1);
    passed("a ray crosses a triangle from both sides with the barycentric coordinates worked out by hand");
}

static double between(double least, double most) {
    return least + (most - least) * random_share();
}

static vec3 somewhere(double size) {
    return (vec3){between(-size, size), between(-size, size), between(-size, size)};
}

// Two triangles on the two sides of an edge, and rays to points of the edge, which no double is exactly on.
static void leave_no_gap(void) {
    int both = 0;
    for (int i = 0; i < 200000; i++) {
        vec3 a = somewhere(10), b = somewhere(10), middle = scale(add(a, b), 0.5), off = somewhere(3);
        vec3 origin = somewhere(20), at = add(a, scale(subtract(b, a), random_share()));
        ray way = {origin, subtract(at, origin)};
        // The two other corners are on the two sides of the plane of the edge and the origin.
        vec3 plane = cross(subtract(a, origin), subtract(b, origin));
        double away = dot(plane, off);
        if (fabs(away) < 1e-3 * length(plane)) {
            continue;
        }
        const vec3 one[3] = {a, b, add(middle, off)}, other[3] = {b, a, subtract(middle, off)};
        double t;
        vec3 weights;
        bool first = hit_triangle(&way, one, &t, &weights), second = hit_triangle(&way, other, &t, &weights);
        CHECK(first || second);
        both += first && second;
    }
    CHECK(both < 20000); // the ray is on the edge to the last bit for a few of them
    passed("of 200,000 rays to the edge between two triangles, none goes through");
}

static void cross_boxes(void) {
    box cube = {{-1, -1, -1}, {1, 1, 1}};
    vec3 along = inverse_direction((vec3){0, 0, -1}), slanted = inverse_direction((vec3){1, 1, 1});
    CHECK(hit_box(&cube, (vec3){0, 0, 5}, along, 0, HUGE_VAL) == 4);
    CHECK(hit_box(&cube, (vec3){0.999999, -0.999999, 5}, along, 0, HUGE_VAL) == 4); // beside an edge
    CHECK(hit_box(&cube, (vec3){1.5, 0, 5}, along, 0, HUGE_VAL) == HUGE_VAL);
    CHECK(hit_box(&cube, (vec3){0, 0, 5}, along, 0, 3) == HUGE_VAL); // it begins after the end of the ray
    CHECK(hit_box(&cube, (vec3){0, 0, 5}, along, 7, HUGE_VAL) == HUGE_VAL); // and ends before its beginning
    CHECK(hit_box(&cube, (vec3){0, 0, 0}, along, 0.5, HUGE_VAL) == 0.5);    // from inside
    CHECK(hit_box(&cube, (vec3){-3, -3, -3}, slanted, 0, HUGE_VAL) == 2);
    passed("a ray goes into a box where it should by hand, and between two distances");
}

void test_rays(void) {
    cross_spheres();
    cross_far_spheres();
    cross_the_plane();
    cross_a_triangle();
    leave_no_gap();
    cross_boxes();
}
