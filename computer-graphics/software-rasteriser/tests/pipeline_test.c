// The stages together, on small scenes whose pictures can be worked out in another way.
#include "check.h"
#include "numbers.h"
#include "pipeline.h"

static scene read_scene(const char *text) {
    scene world;
    error problem;
    if (!load_scene(&world, write_file(0, "test.scene", text), &problem)) {
        printf("%s\n", problem.text);
        exit(1);
    }
    return world;
}

static frame draw(const scene *world, const settings *how) {
    frame drawn = create_frame(how->width, how->height);
    transform_vertices(&drawn, world);
    assemble_triangles(&drawn, world, how->keep_back_faces);
    rasterise(&drawn);
    return drawn;
}

// The direction from the eye through the middle of a pixel, with length 1 along the direction of the view.
static vec3 through_pixel(const scene *world, const settings *how, int x, int y) {
    vec3 back = normalize(subtract(world->eye, world->target)),
         right = normalize(cross((vec3){0, 1, 0}, back));
    vec3 up = cross(back, right);
    double high = sine(world->angle / 2) / cosine(world->angle / 2), wide = high * how->width / how->height;
    vec3 across = scale(right, wide * (2 * (x + 0.5) / how->width - 1));
    return add(scale(back, -1), add(across, scale(up, high * (1 - 2 * (y + 0.5) / how->height))));
}

// The ground goes from behind the camera to the horizon, so the near plane cuts it. Each pixel is compared
// with the point where its line from the eye meets the ground.
static void clip_the_ground(void) {
    scene world = read_scene("camera 0 1 0  0 0.7 -1  70\nclip 1.5 60\nplane 80 80 color #808080\n");
    settings how = {.width = 160, .height = 120};
    for (int turn = 0; turn < 8; turn++) {
        frame drawn = draw(&world, &how);
        CHECK(drawn.counts.clipped > 0);
        for (int y = 0; y < how.height; y++) {
            for (int x = 0; x < how.width; x++) {
                vec3 way = through_pixel(&world, &how, x, y);
                double distance =
                    way.y < 0 ? -world.eye.y / way.y : HUGE_VAL; // along the direction of the view
                vec3 place = add(world.eye, scale(way, way.y < 0 ? distance : 0));
                double side = fmax(fabs(place.x), fabs(place.z));
                fragment found;
                bool covered = fragment_at(&drawn, &world, &how, x, y, &found);
                if (distance > 1.51 && distance < 55 && side < 39) {
                    CHECK(covered);
                    CHECK(drawn.layers[y * how.width + x] == 1);
                    if (covered) {
                        CHECK_VECTOR(found.position, place, 0.002 * distance * distance);
                    }
                } else if (distance < 1.49 || distance > 65 || side > 41) {
                    CHECK(!covered);
                }
            }
        }
        free_frame(&drawn);
        mat4 turned = rotation((vec3){0, 47, 0});
        world.target = add(world.eye, transform_direction(&turned, subtract(world.target, world.eye)));
    }
    free_scene(&world);
    passed("the near plane cuts a ground that goes behind the camera, and the pixels see the points that "
           "they should");
}

// Inside a closed shape every pixel has a wall in front, however the triangles are cut by the sides of the
// view.
static void look_at_the_walls(void) {
    static const char *const ROOMS[] = {
        "camera 0.3 0.2 0.1  1 0 0  100\nclip 0.01 100\nsphere 3 detail 11 7 color #ffffff\n",
        "camera 0.3 0.2 0.1  1 0 0  140\nclip 0.01 100\nbox 4 3 5 color #ffffff\n",
        "camera 0.3 0.2 0.1  1 0 0  60\nclip 0.01 100\ncylinder 2 1 4 detail 9 turn 20 30 40 color "
        "#ffffff\n"};
    settings how = {.width = 90, .height = 60, .keep_back_faces = true};
    for (int room = 0; room < 3; room++) {
        scene world = read_scene(ROOMS[room]);
        for (int look = 0; look < 60; look++) {
            world.target =
                add(world.eye, (vec3){random_share() - 0.5, random_share() - 0.5, random_share() - 0.5});
            frame drawn = draw(&world, &how);
            CHECK(drawn.counts.pixels == how.width * how.height);
            CHECK(drawn.counts.fragments == how.width * how.height);
            fragment wall;
            CHECK(fragment_at(&drawn, &world, &how, 45, 30, &wall));
            CHECK(dot(wall.normal, subtract(world.eye, wall.position)) >
                  0); // it is lit on the side that is seen
            free_frame(&drawn);
        }
        free_scene(&world);
    }
    passed("from inside a sphere, a box or a cylinder, in 60 directions each, every pixel has one wall: no "
           "holes");
}

// Two triangles on the two sides of an edge from in front of the camera to behind it, with the edge in both
// directions.
static void cut_an_edge_once(void) {
    scene world = read_scene("camera 0 0 0  0 0 -1  90\nclip 1 100\nbox 1 1 1 color #ffffff\n");
    free_mesh(&world.meshes[0]);
    for (int round = 0; round < 500; round++) {
        mesh shape = {0};
        add_position(&shape, (vec3){random_share(), random_share(), -5 - random_share()});
        add_position(&shape, (vec3){random_share(), random_share(), 3 + random_share()});
        add_position(&shape, (vec3){-40, random_share(), -5});
        add_position(&shape, (vec3){40, random_share(), -5});
        add_triangle(&shape, (triangle){{0, 1, 2}, {-1, -1, -1}, {-1, -1, -1}, 0});
        add_triangle(&shape, (triangle){{1, 0, 3}, {-1, -1, -1}, {-1, -1, -1}, 0});
        world.meshes[0] = shape;
        frame drawn = create_frame(16, 16);
        transform_vertices(&drawn, &world);
        assemble_triangles(&drawn, &world, true);
        // The corner of the cut has a part of the two ends of the edge and nothing of the third corner.
        double near_end[2] = {0, 0}, inverse_w[2] = {0, 0};
        for (int i = 0; i < drawn.triangle_count; i++) {
            const screen_triangle *piece = &drawn.triangles[i];
            for (int corner = 0; corner < 3; corner++) {
                vec3 weights = piece->weights[corner];
                if (weights.z == 0 && weights.x > 0 && weights.y > 0) {
                    near_end[piece->triangle] = piece->triangle == 0 ? weights.x : weights.y;
                    inverse_w[piece->triangle] = piece->inverse_w[corner];
                }
            }
        }
        CHECK(near_end[0] > 0 && near_end[0] == near_end[1] && inverse_w[0] == inverse_w[1]);
        free_frame(&drawn);
        free_mesh(&shape);
    }
    world.meshes[0] = (mesh){0};
    free_scene(&world);
    passed("two triangles that share an edge are cut at the same point of it, to the last bit");
}

static void cull_back_faces(void) {
    scene world =
        read_scene("camera 3 2 4  0 0 0  45\nbox 1 1 1 color #ff8800\nsphere 0.4 at 1.2 0 0 color #0088ff\n"
                   "sun 1 2 3 #ffffff 1\n");
    settings how = {.width = 120, .height = 90}, all = {.width = 120, .height = 90, .keep_back_faces = true};
    frame box = create_frame(how.width, how.height);
    pipeline_counts culled, kept;
    image one = render(&world, &how, &culled), other = render(&world, &all, &kept);
    CHECK(memcmp(one.pixels, other.pixels, sizeof(vec3) * 120 * 90) == 0);
    CHECK(culled.back_faces > 0 && kept.back_faces == 0 && kept.fragments > culled.fragments);
    CHECK(culled.back_faces + culled.drawn == kept.drawn && culled.pixels == kept.pixels);
    world.object_count = 1; // only the box, which shows three of its sides
    transform_vertices(&box, &world);
    assemble_triangles(&box, &world, false);
    CHECK(box.counts.drawn == 6 && box.counts.back_faces == 6);
    free_frame(&box);
    free_image(&one);
    free_image(&other);
    free_scene(&world);
    passed(
        "a closed shape has the same picture without its back faces, and a box shows 6 of its 12 triangles");
}

// A wall from the left of the screen, 1 metre away, to its right, 3 metres away, with u from 0 to 1 along it.
static void correct_the_perspective(void) {
    write_file(
        1, "wall.obj.txt",
        "v -1 -1 -1\nv 3 -3 -3\nv 3 3 -3\nv -1 1 -1\nvt 0 0\nvt 1 0\nvt 1 1\nvt 0 1\nf 1/1 2/2 3/3 4/4\n");
    scene world = read_scene("camera 0 0 0  0 0 -1  90\nclip 0.5 10\nmesh wall.obj.txt\n");
    settings correct = {.width = 2, .height = 2}, affine = {.width = 2, .height = 2, .affine = true};
    frame drawn = draw(&world, &correct);
    CHECK(drawn.counts.pixels == 4);
    for (int y = 0; y < 2; y++) {
        // A quarter of the way on the screen: (0.25 / 3) / (0.75 / 1 + 0.25 / 3) = 0.1 of the way along the
        // wall.
        fragment left, right;
        CHECK(fragment_at(&drawn, &world, &correct, 0, y, &left) &&
              fragment_at(&drawn, &world, &correct, 1, y, &right));
        CHECK_NEAR(left.uv.u, 0.1, 1e-12);
        CHECK_NEAR(right.uv.u, 0.5, 1e-12);
        CHECK_NEAR(left.position.z, -1.2, 1e-12); // 0.9 of 1 metre and 0.1 of 3
        CHECK_NEAR(right.position.z, -2, 1e-12);
        CHECK_NEAR(right.position.x, 1, 1e-12);
        fragment_at(&drawn, &world, &affine, 0, y, &left);
        fragment_at(&drawn, &world, &affine, 1, y, &right);
        CHECK_NEAR(left.uv.u, 0.25, 1e-12);
        CHECK_NEAR(right.uv.u, 0.75, 1e-12);
    }
    free_frame(&drawn);
    free_scene(&world);
    passed("the interpolation corrects the perspective: a quarter of the way on the screen is a tenth of the "
           "wall");
}

// The triangle that the concept note follows through the stages, at the pixel (4, 4) of a screen of 8 by 8.
static void follow_the_note(void) {
    write_file(1, "note.obj.txt", "v -1 -1 -2\nv 4 -4 -4\nv 0 2 -2\nf 1 2 3\n");
    scene world = read_scene("camera 0 0 0  0 0 -1  90\nclip 1 5\nmesh note.obj.txt\n");
    settings how = {.width = 8, .height = 8};
    frame drawn = draw(&world, &how);
    CHECK_VECTOR(((vec3){drawn.clip[1].x, drawn.clip[1].y, drawn.clip[1].z}), ((vec3){4, -4, 3.5}), 1e-12);
    CHECK_NEAR(drawn.clip[1].w, 4, 1e-12);
    const screen_triangle *piece = &drawn.triangles[0]; // A, C and B, because y goes down
    CHECK(piece->x[0] == 2 * SUBPIXELS && piece->y[0] == 6 * SUBPIXELS && piece->x[1] == 4 * SUBPIXELS &&
          piece->y[1] == 0);
    CHECK(piece->x[2] == 8 * SUBPIXELS && piece->y[2] == 8 * SUBPIXELS &&
          piece->area == 40LL * SUBPIXELS * SUBPIXELS);
    fragment at;
    CHECK(fragment_at(&drawn, &world, &how, 4, 4, &at));
    CHECK_VECTOR(at.screen_weights, ((vec3){0.35, 0.35, 0.3}), 1e-12);
    CHECK_NEAR(drawn.depths[4 * 8 + 4], 0.4375, 1e-12);
    CHECK_VECTOR(at.weights, ((vec3){7.0 / 17, 3.0 / 17, 7.0 / 17}), 1e-12);
    CHECK_NEAR(at.position.z, -40.0 / 17, 1e-12);
    free_frame(&drawn);
    free_scene(&world);
    passed("the triangle of the concept note has the numbers of the note after each stage");
}

static void shade_flat_and_smooth(void) {
    scene world = read_scene("camera 0 0 4  0 0 0  40\nsun 1 1 1 #ffffff 1\nshine #ffffff 20\n"
                             "sphere 1 detail 12 8 color #c04040\n");
    settings flat = {.width = 100, .height = 100, .flat = true}, smooth = {.width = 100, .height = 100};
    frame drawn = draw(&world, &flat);
    image one = shade(&drawn, &world, &flat), other = shade(&drawn, &world, &smooth);
    vec3 colors[12 * 8 * 2];
    bool seen[12 * 8 * 2] = {false};
    int different = 0;
    for (int i = 0; i < 100 * 100; i++) {
        if (drawn.front[i] < 0) {
            CHECK(length(one.pixels[i]) == 0);
            continue;
        }
        int number = drawn.triangles[drawn.front[i]].triangle;
        CHECK(!seen[number] || length(subtract(colors[number], one.pixels[i])) == 0);
        colors[number] = one.pixels[i];
        seen[number] = true;
        different += length(subtract(one.pixels[i], other.pixels[i])) > 0;
        // The normal of a sphere is the point itself; inside the flat triangles the interpolated one is close
        // to it.
        fragment at;
        fragment_at(&drawn, &world, &smooth, i % 100, i / 100, &at);
        CHECK_VECTOR(at.normal, normalize(at.position), 0.02);
    }
    CHECK(different > 1000);
    free_image(&one);
    free_image(&other);
    free_frame(&drawn);
    free_scene(&world);
    passed("flat shading gives one colour to each triangle, and the normals of a smooth sphere point away "
           "from its middle");
}

// Corners anywhere, also very far away, behind the camera and in the plane of the eye.
static void survive_strange_numbers(void) {
    static const double SIZES[] = {1e-9, 0.01, 1, 100, 1e6, 1e9};
    settings how = {.width = 31, .height = 17, .keep_back_faces = true};
    for (int round = 0; round < 400; round++) {
        mesh shape = {0};
        for (int i = 0; i < 24; i++) {
            double size = SIZES[random_between(0, 5)];
            add_position(&shape, (vec3){size * random_between(-2, 2), size * (random_share() - 0.5),
                                        size * random_between(-1, 1)});
        }
        for (int i = 0; i < 24; i++) {
            add_triangle(&shape,
                         (triangle){{random_between(0, 23), random_between(0, 23), random_between(0, 23)},
                                    {-1, -1, -1},
                                    {-1, -1, -1},
                                    0});
        }
        scene world = read_scene(
            "camera 0 0 1  0 0 0  90\nclip 1 1000\nlamp 0 0 0 #ffffff 1\nbox 1 1 1 color #ffffff\n");
        free_mesh(&world.meshes[0]);
        world.meshes[0] = shape;
        for (int show = SHOW_PICTURE; show <= SHOW_HIGHLIGHTS; show++) {
            how.show = (view)show;
            how.flat = show % 2 == 0;
            pipeline_counts counts;
            image picture = render(&world, &how, &counts);
            CHECK(counts.triangles == counts.outside + counts.back_faces + counts.empty + counts.drawn);
            for (int i = 0; i < 31 * 17; i++) {
                CHECK(isfinite(length(picture.pixels[i])));
            }
            free_image(&picture);
        }
        free_scene(&world);
    }
    passed("400 meshes with corners up to 1e9 metres away are drawn without an overflow, and every pixel is "
           "a number");
}

void test_pipeline(void) {
    clip_the_ground();
    look_at_the_walls();
    cut_an_edge_once();
    cull_back_faces();
    correct_the_perspective();
    follow_the_note();
    shade_flat_and_smooth();
    survive_strange_numbers();
}
