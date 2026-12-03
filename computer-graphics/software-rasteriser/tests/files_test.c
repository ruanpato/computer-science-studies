// The files that the program reads and writes: OBJ, MTL, scenes, PPM and BMP. A wrong file is refused with
// its line.
#include "check.h"
#include "image.h"
#include "scene.h"

static void read_an_obj(void) {
    write_file(
        0, "good.mtl.txt",
        "# two colours\nnewmtl red\nKd 1 0 0\nKs 1 1 1\nNs 12.4\nillum 2\n\nnewmtl grey\nKd 0.5 0.5 0.5\n");
    const char *path = write_file(1, "good.obj.txt",
                                  "mtllib good.mtl.txt\no a_square_and_more\n"
                                  "v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0 1.0\n"
                                  "vt 0.25 0.75\nvt 1\nvn 0 0 2\n"
                                  "f 1 2 3 4\n"
                                  "usemtl red\ns off\n"
                                  "f 1/1 2/2 3/1\n"
                                  "f 1//1 2//1 3//1 # a comment\n"
                                  "f -4/-2/-1 -3/-1/-1 -1/1/1\n");
    scene world;
    error problem = {""};
    bool loaded = load_scene(&world, path, &problem);
    CHECK(loaded);
    if (!loaded) {
        printf("%s\n", problem.text);
        return;
    }
    const mesh *shape = &world.meshes[0];
    CHECK(shape->position_count == 4 && shape->uv_count == 2 && shape->normal_count == 1 &&
          shape->triangle_count == 5);
    const triangle *faces = shape->triangles;
    CHECK(memcmp(faces[0].position, (int[3]){0, 1, 2}, sizeof(int[3])) == 0 && faces[0].normal[0] == -1 &&
          faces[0].uv[2] == -1);
    CHECK(memcmp(faces[1].position, (int[3]){0, 2, 3}, sizeof(int[3])) == 0); // the second half of the square
    CHECK(memcmp(faces[2].uv, (int[3]){0, 1, 0}, sizeof(int[3])) == 0 && faces[2].normal[0] == -1);
    CHECK(memcmp(faces[3].normal, (int[3]){0, 0, 0}, sizeof(int[3])) == 0 && faces[3].uv[0] == -1);
    CHECK(memcmp(faces[4].position, (int[3]){0, 1, 3}, sizeof(int[3])) == 0 &&
          memcmp(faces[4].uv, (int[3]){0, 1, 0}, sizeof(int[3])) == 0 && faces[4].normal[2] == 0);
    CHECK(shape->uvs[1].u == 1 && shape->uvs[1].v == 0);
    CHECK(strcmp(world.materials[faces[0].material].name, "no material") == 0);
    const material *red = &world.materials[faces[4].material];
    CHECK(strcmp(red->name, "red") == 0 && red->exponent == 12 && red->color.x == 1 && red->color.y == 0 &&
          red->shine.z == 1);
    CHECK_NEAR(world.materials[find_material(&world, "grey")].color.y, 0.21404114, 1e-8);
    free_scene(&world);
    passed("an OBJ file gives its positions, normals, points of the texture, polygons and materials");
}

// A file that is refused: its text, and what the message has.
typedef struct {
    const char *text, *message;
} wrong;

static void refuse(const char *name, const wrong *files, size_t count) {
    for (size_t i = 0; i < count; i++) {
        scene world;
        error problem = {""};
        bool refused = !load_scene(&world, write_file(0, name, files[i].text), &problem);
        if (!refused || strstr(problem.text, files[i].message) == NULL) {
            check(false, __FILE__, __LINE__, files[i].message);
            printf("        but it says: %s\n", refused ? problem.text : "nothing, and takes the file");
        }
        if (!refused) {
            free_scene(&world);
        }
    }
}

static void refuse_wrong_objs(void) {
    write_file(1, "wrong.mtl.txt", "newmtl a\nKd 1 0\n");
    static const wrong FILES[] = {
        {"v 0 0\n", "wrong.obj.txt, line 1: `v` needs 3 numbers, and here it has 2"},
        {"v 0 0 0\nv 1 zero 0\n", "line 2: zero is not a number"},
        {"v 0 0 1e30\n", "line 1: 1e30 is not a number"},
        {"v 0 0 nan\n", "line 1: nan is not a number"},
        {"# a comment\n\nv 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 4\n", "line 6: the corner 4 is wrong"},
        {"v 0 0 0\nv 1 0 0\nv 0 1 0\nf 0 1 2\n", "line 4: the corner 0 is wrong"},
        {"v 0 0 0\nv 1 0 0\nv 0 1 0\nf -4 -2 -1\n", "line 4: the corner -4 is wrong"},
        {"v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1/1 2 3\n", "there are 3 `v`, 0 `vt` and 0 `vn`"},
        {"v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1// 2// 3//\n", "line 4: the corner 1// is wrong"},
        {"v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3x\n", "line 4: the corner 3x is wrong"},
        {"v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 99999999999999999999\n", "line 4: the corner 9999"},
        {"v 0 0 0\nv 1 0 0\nf 1 2\n", "line 3: a face needs at least 3 corners, and here it has 2"},
        {"usemtl gold\n", "line 1: there is no material named gold"},
        {"mtllib nowhere.mtl\n", "nowhere.mtl: "},
        {"mtllib wrong.mtl.txt\n", "wrong.mtl.txt, line 2: `Kd` needs 3 numbers, and here it has 2"},
        {"curv 1 2 3\n", "line 1: `curv` is not a word that this reader of OBJ files knows"},
        {"v 0 0 0\n", "there is no face in it"},
        {"", "there is no face in it"},
        {"\x89PNG\r\n\x1a\n", "line 1: `\x89PNG` is not a word"}};
    refuse("wrong.obj.txt", FILES, sizeof FILES / sizeof FILES[0]);

    char *text = malloc(6000); // one line that is too long, and one with too many words
    memset(text, 'x', 5000);
    strcpy(text + 5000, "\n");
    const wrong TOO_LONG = {text, "line 1: the line has more than 4094 characters"};
    refuse("wrong.obj.txt", &TOO_LONG, 1);
    strcpy(text, "f");
    for (int i = 0; i < 600; i++) {
        strcat(text, " 1");
    }
    const wrong TOO_MANY = {text, "line 1: the line has more than 512 words"};
    refuse("wrong.obj.txt", &TOO_MANY, 1);
    free(text);

    scene world;
    error problem;
    CHECK(!load_scene(&world, "build/checked/nowhere.obj", &problem) &&
          strstr(problem.text, "nowhere.obj: ") != NULL);
    passed("a wrong OBJ or MTL file is refused, and the message says the file, the line and the mistake");
}

static void read_a_scene(void) {
    const char *path = write_file(0, "good.scene",
                                  "# a comment\n"
                                  "camera 1 2 3  4 5 6  50 # another one\n"
                                  "texture flag\npixel r #ff0000\npixel w #ffffff\nrow rw\nrow ww\n"
                                  "material cloth #ffffff texture flag shine #808080 9 mirror 0.25\n"
                                  "material lens #ffffff glass 1.5\n"
                                  "sun 0 3 0 #ffffff 2\nlamp 1 1 1 #ffffff 0.5\n"
                                  "group at 10 0 0 turn 0 90 0\n"
                                  "  group at 0 0 1\n"
                                  "    box 1 1 1 at 0 0 1 stretch 1 2 3 material cloth\n"
                                  "  end\n"
                                  "end\n"
                                  "shine #ffffff 5\n"
                                  "sphere 2 detail 8 4 color #00ff00\n"
                                  "cylinder 0 1 2 detail 6 color #00ff00\n"
                                  "plane 6 3 repeat 2 material lens\n");
    scene world;
    error problem = {""};
    bool loaded = load_scene(&world, path, &problem);
    CHECK(loaded);
    if (!loaded) {
        printf("%s\n", problem.text);
        return;
    }
    CHECK(world.eye.x == 1 && world.target.z == 6 && world.angle == 50);
    CHECK(world.light_count == 2 && world.lights[0].far_away && world.lights[0].at.y == 1 &&
          world.lights[0].color.x == 2);
    CHECK(world.object_count == 4);
    // Turned a quarter about y, what is 2 metres in front, on z, is 2 metres to the right, on x.
    CHECK_VECTOR(transform_point(&world.objects[0].model, (vec3){0, 0, 0}), ((vec3){12, 0, 0}), 1e-12);
    CHECK_VECTOR(transform_point(&world.objects[0].model, (vec3){0, 0.5, 0.5}), ((vec3){13.5, 1, 0}), 1e-12);
    CHECK(world.meshes[1].triangle_count == 8 * 4 * 2 - 2 * 8 && world.meshes[2].triangle_count == 6 + 6);
    const material *green = &world.materials[world.meshes[1].triangles[0].material];
    CHECK(green->exponent == 5 && green->color.y == 1 &&
          world.meshes[2].triangles[0].material == world.meshes[1].triangles[0].material);
    // What the meshes stand for, and the two kinds of material that only matter to rays.
    const object *ball = &world.objects[1], *ground = &world.objects[3];
    CHECK(world.objects[0].kind == MESH_OBJECT && world.objects[2].kind == MESH_OBJECT);
    CHECK(ball->kind == SPHERE_OBJECT && ball->size[0] == 2 && &world.materials[ball->material] == green);
    CHECK(ground->kind == PLANE_OBJECT && ground->size[0] == 6 && ground->size[1] == 3 &&
          ground->repeat == 2);
    CHECK(world.materials[ground->material].glass == 1.5 && world.materials[ground->material].mirror == 0);
    CHECK(world.materials[find_material(&world, "cloth")].mirror == 0.25 && green->glass == 0);
    const texture *flag = &world.textures[0];
    CHECK(flag->width == 2 && flag->height == 2);
    CHECK(texture_color(flag, 0.25, 0.75).y == 0 && texture_color(flag, 0.75, 0.75).y == 1);
    CHECK(texture_color(flag, 0.25, 0.25).y == 1 && texture_color(flag, 5.25, -3.25).y == 0); // it repeats
    orbit_camera(&world, 360);
    CHECK_VECTOR(world.eye, ((vec3){1, 2, 3}), 1e-12);
    free_scene(&world);
    passed("a scene gives its camera, lights, materials and textures, and its shapes in the frames of their "
           "groups");
}

static void refuse_wrong_scenes(void) {
    static const wrong FILES[] = {
        {"pyramid 1 2 3\n", "wrong.scene, line 1: `pyramid` is not a word of the scene format"},
        {"box 1 1 color #ffffff\n", "line 1: color is not a number"},
        {"box 1 1\n", "line 1: `box` needs 3 numbers"},
        {"box 1 1 0 color #ffffff\n", "line 1: the sizes of a box are positive"},
        {"cylinder 0 0 1 color #ffffff\n", "line 1: the sizes of a cylinder are positive"},
        {"box 1 1 1\n", "line 1: a box needs `color` or `material`"},
        {"box 1 1 1 color red\n", "line 1: red is not a colour such as #ff8800"},
        {"box 1 1 1 color\n", "line 1: a colour such as #ff8800 is missing"},
        {"box 1 1 1 material gold\n", "line 1: there is no material named \"gold\" above"},
        {"box 1 1 1 color #ffffff at 1 2\n", "line 1: `at` needs 3 numbers"},
        {"box 1 1 1 color #ffffff stretch 1 -1 1\n", "line 1: `stretch` needs positive numbers"},
        {"box 1 1 1 color #ffffff on fire\n", "line 1: `on` is not at, turn, stretch"},
        {"sphere 1 detail 2 color #ffffff\n", "line 1: `detail` needs a number of faces from 3 to 512"},
        {"group\nbox 1 1 1 color #ffffff\n", "wrong.scene: a `group` has no `end`"},
        {"box 1 1 1 color #ffffff\nend\n", "line 2: `end` without a `group`"},
        {"camera 0 5 0  0 0 0  45\n", "line 1: the camera cannot look straight up"},
        {"camera 0 0 5  0 0 0  180\n", "line 1: the angle of the camera goes from 1 to 170"},
        {"clip 5 1\n", "line 1: `clip` needs a near distance"},
        {"sun 0 0 0 #ffffff 1\n", "line 1: the sun needs a direction"},
        {"lamp 0 0 0 #ffffff -1\n", "line 1: the strength of a light cannot be negative"},
        {"sun 0 1 0 #ffffff\n", "line 1: `sun` takes 5 values, and here it has 4"},
        {"row ab\n", "line 1: `row` comes after a `texture`"},
        {"texture a\npixel x #ffffff\nrow xy\n",
         "line 3: the character at the place 2 of the row has no `pixel` above"},
        {"texture a\npixel x #ffffff\nrow xx\nrow x\n",
         "line 4: this row has 1 pixels, and the one above has 2"},
        {"texture a\nmaterial m #ffffff texture a\n", "line 2: `texture` needs the name of a texture"},
        {"material m #ffffff\nmaterial m #000000\n", "line 2: there is already a material named m"},
        {"material m #ffffff mirror 2\n", "line 1: `mirror` needs a share from 0 to 1"},
        {"material m #ffffff glass 0.5\n", "line 1: `glass` needs an index of refraction from 1 to 4"},
        {"mesh nowhere.obj\n", "nowhere.obj: "},
        {"include wrong.scene\n", "line 1: there are more than 16 files that include each other"},
        {"camera 0 0 5  0 0 0  45\n", "there is nothing to draw in it"}};
    refuse("wrong.scene", FILES, sizeof FILES / sizeof FILES[0]);
    passed("a wrong scene is refused, and the message says the file, the line and the mistake");
}

static void write_pictures(void) {
    image picture = create_image(3, 2);
    picture.pixels[0] = (vec3){1, 0, 0};
    picture.pixels[2] = (vec3){0, 0.2158605, 5};
    picture.pixels[3] = (vec3){1, 1, 1};
    static const unsigned char PPM[] = {'P',  '6', '\n', '3', ' ', '2', '\n', '2', '5', '5',
                                        '\n', 255, 0,    0,   0,   0,   0,    0,   128, 255,
                                        255,  255, 255,  0,   0,   0,   0,    0,   0};
    unsigned char bytes[100];
    error problem;
    CHECK(write_image(&picture, "build/checked/small.ppm", &problem));
    FILE *in = fopen("build/checked/small.ppm", "rb");
    CHECK(in != NULL && fread(bytes, 1, sizeof bytes, in) == sizeof PPM &&
          memcmp(bytes, PPM, sizeof PPM) == 0);
    fclose(in);
    // BMP: 54 bytes, the bottom row first, blue before red, and each row filled to a multiple of 4 bytes.
    CHECK(write_image(&picture, "build/checked/small.bmp", &problem));
    in = fopen("build/checked/small.bmp", "rb");
    CHECK(in != NULL && fread(bytes, 1, sizeof bytes, in) == 54 + 2 * 12);
    fclose(in);
    CHECK(bytes[0] == 'B' && bytes[1] == 'M' && bytes[2] == 78 && bytes[10] == 54 && bytes[18] == 3 &&
          bytes[22] == 2 && bytes[28] == 24);
    static const unsigned char ROWS[] = {255, 255, 255, 0, 0, 0, 0,   0,   0, 0, 0, 0,
                                         0,   0,   255, 0, 0, 0, 255, 128, 0, 0, 0, 0};
    CHECK(memcmp(bytes + 54, ROWS, sizeof ROWS) == 0);
    CHECK(!write_image(&picture, "build/nowhere/small.ppm", &problem) &&
          strstr(problem.text, "small.ppm: ") != NULL);
    free_image(&picture);
    passed("a picture becomes the bytes of a PPM file and of a BMP file that were worked out by hand");
}

void test_files(void) {
    read_an_obj();
    refuse_wrong_objs();
    read_a_scene();
    refuse_wrong_scenes();
    write_pictures();
}
