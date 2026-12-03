// The tree of boxes against asking every shape.
#include "check.h"
#include "tree.h"

static double between(double least, double most) {
    return least + (most - least) * random_share();
}

static vec3 somewhere(double size) {
    return (vec3){between(-size, size), between(-size, size), between(-size, size)};
}

static const char *const MIXED = "material glass #ffffff glass 1.5\n"
                                 "box 1 2 3 at 4 0 0 turn 20 40 60 color #ffffff\n"
                                 "sphere 1 at -3 0 1 turn 0 30 20 stretch 1 3 0.5 color #ffffff\n"
                                 "sphere 0.7 at 0 2 -2 material glass\n"
                                 "sphere 0.7 at 0 2 -2 material glass\n"
                                 "cylinder 0 1 2 at 0 -2 0 turn 70 0 10 color #ffffff\n"
                                 "plane 8 6 at 0 -3 0 turn 10 20 0 color #ffffff\n"
                                 "sphere 2 at 1 1 6 detail 40 20 color #ffffff\n"
                                 "plane 3 3 at 0 3 0 turn 90 0 0 material glass\n";

static bool load(const char *text, scene *world) {
    error problem = {""};
    bool loaded = load_scene(world, write_file(0, "test.scene", text), &problem);
    CHECK(loaded);
    printf("%s", problem.text);
    return loaded;
}

// What `find_first` has to find, without the tree.
static bool ask_everything(const tree *shapes, const ray *way, double least, double most, shape_choice which,
                           hit *found) {
    bool met = false;
    for (int i = 0; i < shapes->piece_count; i++) {
        bool glass = shapes->world->materials[shapes->pieces[i].material].glass > 0;
        if (which == ALL_SHAPES || glass == (which == GLASS_SHAPES)) {
            if (hit_piece(shapes, &shapes->pieces[i], way, least, most, found)) {
                met = true;
                most = found->t;
            }
        }
    }
    return met;
}

static void agree_with_every_shape(void) {
    scene world;
    if (!load(MIXED, &world)) {
        return;
    }
    for (int triangles = 0; triangles < 2; triangles++) {
        tree shapes = build_tree(&world, triangles);
        int exact = 0, met = 0;
        for (int i = 0; i < shapes.piece_count; i++) {
            exact += shapes.pieces[i].triangle < 0;
        }
        CHECK(exact == (triangles ? 0 : 6) && shapes.has_glass);
        ray_counts counts = {0};
        for (int i = 0; i < 20000; i++) {
            vec3 origin = somewhere(8), direction = subtract(somewhere(4), origin);
            if (i % 4 == 0) { // along an axis, where a direction has zeros
                direction =
                    i % 8 == 0 ? (vec3){0, i % 16 == 0 ? 1 : -1, 0} : (vec3){i % 16 == 4 ? 2 : -2, 0, 0};
            }
            ray way = {origin, direction};
            double least = i % 3 == 0 ? 0.5 : 0, most = i % 5 == 0 ? 1 : HUGE_VAL;
            hit found, expected;
            for (shape_choice which = ALL_SHAPES; which <= GLASS_SHAPES; which++) {
                bool is_met = ask_everything(&shapes, &way, least, most, which, &expected);
                bool is_found = find_first(&shapes, &way, least, most, which, &found, &counts);
                CHECK(is_found == is_met && (!is_met || found.t == expected.t));
                met += is_met;
                if (which == OPAQUE_SHAPES) {
                    CHECK(is_blocked(&shapes, &way, least, most, &counts) == is_met);
                }
            }
        }
        CHECK(met > 10000 && met < 30000); // of 60,000 questions
        free_tree(&shapes);
    }
    free_scene(&world);
    passed("the tree of boxes finds the same shape as asking every one, for 20,000 rays, exact or with "
           "triangles");
}

// The edges of this plane are on the sides of its box, where rounding decides whether a ray is in the box.
static void ask_along_the_borders(void) {
    scene world;
    if (!load("plane 3.3 1.7 at 0.1 2.3 -0.7 color #ffffff\n", &world)) {
        return;
    }
    tree shapes = build_tree(&world, true);
    ray_counts counts = {0};
    int met = 0;
    for (int i = 0; i < 30000; i++) {
        const vec3 *corners = shapes.pieces[i % 2].corners;
        vec3 origin = somewhere(8), from = corners[i % 3],
             to = add(from, scale(subtract(corners[(i + 1) % 3], from), random_share()));
        ray way = {origin, subtract(to, origin)};
        hit found, expected;
        bool is_met = ask_everything(&shapes, &way, 0, HUGE_VAL, ALL_SHAPES, &expected);
        CHECK(find_first(&shapes, &way, 0, HUGE_VAL, ALL_SHAPES, &found, &counts) == is_met);
        met += is_met;
    }
    CHECK(met > 10000);
    free_tree(&shapes);
    free_scene(&world);
    passed("a ray along the side of a box is in it: of 30,000 rays to the edges of a plane, the tree loses "
           "none");
}

static void ask_few_shapes(void) {
    scene world;
    error problem = {""};
    bool loaded = load_scene(&world, "../software-rasteriser/scenes/bus-stop.scene", &problem);
    CHECK(loaded);
    if (!loaded) {
        printf("%s\n", problem.text);
        return;
    }
    tree shapes = build_tree(&world, true);
    CHECK(shapes.piece_count == 26768);
    int held = 0;
    for (int i = 0; i < shapes.node_count; i++) {
        held += shapes.nodes[i].count;
    }
    CHECK(held == shapes.piece_count && shapes.depth < 40);
    ray_counts counts = {0};
    for (int i = 0; i < 20000; i++) {
        ray way = {world.eye, subtract(somewhere(5), world.eye)};
        hit found;
        find_first(&shapes, &way, 0, HUGE_VAL, ALL_SHAPES, &found, &counts);
    }
    double asked = (double)counts.shapes / 20000, boxes = (double)counts.boxes / 20000;
    CHECK(asked < 20 && boxes < 120); // of 26,768 triangles
    free_tree(&shapes);
    free_scene(&world);
    passed("in the bus stop a ray asks less than 20 of the 26,768 triangles, and all of them are in one leaf "
           "each");
}

static void build_odd_trees(void) {
    // 300 boxes in the same place have no border between them, and one sphere is a tree too.
    static char text[300 * 32 + 1];
    for (int i = 0; i < 300; i++) {
        strcat(text, "box 1 1 1 color #ffffff\n");
    }
    const char *const texts[] = {text, "sphere 1 color #ffffff\n"};
    const int sizes[] = {3600, 1};
    for (int i = 0; i < 2; i++) {
        scene world;
        if (!load(texts[i], &world)) {
            return;
        }
        tree shapes = build_tree(&world, false);
        CHECK(shapes.piece_count == sizes[i]);
        ray_counts counts = {0};
        ray way = {{0.1, 0.2, 5}, {0, 0, -1}};
        hit found;
        CHECK(find_first(&shapes, &way, 0, HUGE_VAL, ALL_SHAPES, &found, &counts));
        CHECK_NEAR(found.t, i == 0 ? 4.5 : 5 - sqrt(0.95), 1e-14);
        free_tree(&shapes);
        free_scene(&world);
    }
    passed("300 boxes in the same place and a single sphere make trees that work");
}

// Rays in all directions from inside closed shapes, also through their corners and the middles of their
// edges.
static void find_a_wall_everywhere(void) {
    scene world;
    if (!load("sphere 2 at 1 2 3 turn 10 20 30 stretch 1 2 1.5 detail 30 20 color #ffffff\n"
              "box 1 2 3 at 1 2 3 turn 50 10 30 color #ffffff\n"
              "cylinder 1 2 3 at 1 2 3 turn 40 20 10 detail 30 color #ffffff\n"
              "box 1 2 3 at 1 2 3 color #ffffff\n", // its corners are the ones of the boxes of the tree
              &world)) {
        return;
    }
    for (int i = 0; i < 4; i++) {
        scene alone = world;
        alone.objects = &world.objects[i];
        alone.object_count = 1;
        tree shapes = build_tree(&alone, true);
        ray_counts counts = {0};
        for (int j = 0; j < 30000; j++) {
            vec3 origin = add((vec3){1, 2, 3}, somewhere(0.2)), direction = somewhere(1);
            const piece *one = &shapes.pieces[random_between(0, shapes.piece_count - 1)];
            if (j % 3 == 1) {
                direction = subtract(one->corners[j % 9 / 3], origin);
            } else if (j % 3 == 2) {
                direction = subtract(scale(add(one->corners[0], one->corners[1]), 0.5), origin);
            }
            ray way = {origin, direction};
            hit found;
            CHECK(find_first(&shapes, &way, 0, HUGE_VAL, ALL_SHAPES, &found, &counts));
        }
        free_tree(&shapes);
    }
    free_scene(&world);
    passed(
        "from inside a closed mesh all of 30,000 rays find a wall, also through its corners and its edges");
}

void test_tree(void) {
    agree_with_every_shape();
    ask_along_the_borders();
    ask_few_shapes();
    build_odd_trees();
    find_a_wall_everywhere();
}
