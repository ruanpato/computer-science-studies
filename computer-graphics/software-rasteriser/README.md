**English** · [Português](README.pt-BR.md)

# Software rasteriser

A program in C that draws triangles without a graphics library. It takes meshes through the stages of the graphics pipeline, from the model
transform to the light of each pixel, and writes the picture to a file. It can also draw what each stage knows, so that the pipeline can be
watched from the first vertex to the last pixel. The main scene is the bus stop of [threejs-scene](../threejs-scene/README.md).

| | |
|---|---|
| Area | [Computer graphics](../README.md) |
| Language and tools | C11 with its standard library, Make; Python 3 for one test |
| Runs in | `c-cpp` |

## What it asks

The work does in software what a graphics card and its driver do for a program such as three.js:

- vectors and 4x4 matrices, with the model, view and perspective projection transforms;
- triangles turned into pixels with barycentric coordinates and a z-buffer;
- back-face culling, and clipping against the near plane;
- Phong lighting (ambient, diffuse and specular), with one light for each triangle or for each pixel;
- meshes read from OBJ files;
- pictures written as PPM files, and sample scenes drawn by one command.

## Contents

| File | What it holds |
|---|---|
| [src/vec.h](src/vec.h), [src/numbers.h](src/numbers.h) | vectors, matrices and transforms; the sine, the powers and the fifth root that the pictures need |
| [src/mesh.h](src/mesh.h), [src/obj.h](src/obj.h) | triangle meshes, the four shapes and the reader of OBJ and MTL files |
| [src/scene.h](src/scene.h) | the scene: camera, lights, materials, textures and placed meshes, and the text format they are read from |
| [src/lighting.h](src/lighting.h) | Phong lighting |
| [src/pipeline.h](src/pipeline.h) | the stages, one function each |
| [src/image.h](src/image.h) | the picture: linear light, sRGB, PPM, BMP and the preview in the terminal |
| [src/cli.h](src/cli.h), [src/main.c](src/main.c) | the options and the program |
| [scenes/](scenes/) | the sample scenes; [scenes/parts/](scenes/parts/) has the files that they use |
| [render.sh](render.sh), [demo.sh](demo.sh) | draw every scene; play the demo |

The libraries do not know the program: the [ray tracer](../ray-tracer/README.md) uses what is in `src/`, without `main.c`.

### The scenes

| Scene | What is in it |
|---|---|
| [bus-stop.scene](scenes/bus-stop.scene) | the bus stop, the boulder, the cactus, the snowman and the barrel of [objects.js](../threejs-scene/objects.js), with the same camera and lights; 26,768 triangles |
| [bus-arrives.scene](scenes/bus-arrives.scene) | the same, and the bus, which is an OBJ file with a sign as its texture. It does not stop |
| [marbles.scene](scenes/marbles.scene) | four spheres on a board with a texture, under a sun and a lamp |

The objects of the first scene are written by [export-scene.mjs](../threejs-scene/export-scene.mjs) of the three.js work, and a test there
compares the file with `objects.js`. The comment at the start of [src/scene.h](src/scene.h) describes the format. Everything in the scenes
was made for this repository.

The sample OBJ files end with `.obj.txt`, because Git ignores `*.obj` here: it is also the name of compiled files. The program reads any
file whose name does not end with `.scene` as OBJ.

## The pipeline, stage by stage

```mermaid
flowchart LR
    A[mesh] -->|model, view,<br>projection| B[clip space]
    B -->|clip, divide by w,<br>cull| C[triangles on<br>the screen]
    C -->|coverage,<br>z-buffer| D[triangle in front<br>of each pixel]
    D -->|interpolate,<br>light| E[linear light]
    E -->|mix samples,<br>sRGB| F[PPM]
```

Each stage is a function of [src/pipeline.c](src/pipeline.c) that reads what the one before left. The commands run from the root of the
repository, and the pictures go to `build/pictures/` in the folder of the work, which Git ignores. Give the output a name that ends with
`.bmp` for a file that Windows opens.

### 1. Transform the vertices

`transform_vertices` multiplies each position by the model matrix of its object, which places it in the world, then by the view matrix,
which puts the camera at the origin looking along $-z$, and by the projection matrix, which gives clip space. A normal goes through the
transpose of the inverse of the model matrix, so that it stays perpendicular to a surface that was stretched.

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show points -o build/pictures/1-points.ppm
```

### 2. Clip and cull

`assemble_triangles` drops the triangles that are outside the view, cuts the ones that go through the near plane, divides by $w$, rounds
the corners to 1/256 of a pixel and drops the triangles that are seen from behind. In this scene the ground is a square of 200 metres
with the camera over it, and the near plane cuts its two triangles.

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show wireframe -o build/pictures/2-wireframe.ppm
```

The far plane cuts too. At the sides a triangle is only cut when it goes beyond four times the width or the height of the view, which keeps the
numbers of the next stage small; what is outside the screen and inside that limit is never visited.

### 3. Rasterise

`rasterise` visits the pixels in the rectangle around each triangle. Three edge functions, in whole numbers, say whether the middle of the
pixel is inside, and divided by the area of the triangle they are the barycentric coordinates. The z-buffer keeps the depth and the number
of the nearest triangle.

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show triangles -o build/pictures/3-triangles.ppm
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show weights -o build/pictures/3-weights.ppm
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show depth -o build/pictures/3-depth.ppm
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show overdraw -o build/pictures/3-overdraw.ppm
```

`weights` shows the three coordinates as red, green and blue, `depth` shows the z-buffer with what is near in light grey, and `overdraw` is
lighter where more triangles cover the pixel; add `--keep-back-faces` to see what the culling saves.

**The rule of the edges.** A pixel belongs to a triangle when its middle is inside it, or exactly on its top or left edge. A top edge is
horizontal and has the triangle below it; a left edge is any other one with the triangle on its right. Two triangles that share an edge have it
on opposite sides, so the pixels on it belong to one of them: there is no hole and nothing is painted twice. The corners are whole numbers, so
"exactly" has no tolerance.

### 4. Shade

`shade` visits each pixel once, however many triangles cover it, and works out the point, the normal and the place in the texture of the
triangle in front, with the perspective corrected. Then it adds the light:

```math
L = k_d \left( L_a + \sum_i L_i \max(0, \mathbf{n} \cdot \mathbf{l}_i) \right) + k_s \sum_i L_i \max(0, \mathbf{r}_i \cdot \mathbf{v})^n
```

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --show normals -o build/pictures/4-normals.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --show ambient -o build/pictures/4-ambient.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --show diffuse -o build/pictures/4-diffuse.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --show highlights -o build/pictures/4-highlights.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --shading flat -o build/pictures/4-flat.ppm
./run computer-graphics/software-rasteriser run scenes/marbles.scene --shading pixel -o build/pictures/4-pixel.ppm
```

With `--shading flat` the light is worked out in the middle of each triangle of the mesh, with the normal of its plane, and the whole triangle
has it.

**The space of the colours.** The light is added in linear light, where twice the number is twice the light. The colours of the scenes and of
the MTL files are in sRGB, as in CSS, and become linear when they are read; the samples of a pixel are also mixed in linear light; the last step
turns each value into the nearest of the 256 levels of sRGB. Values above 1 become white.

### 5. Write the picture

`write_image` writes a PPM file of the kind P6: a short header in text, and then three bytes for each pixel.

```sh
./run computer-graphics/software-rasteriser run scenes/bus-stop.scene --samples 3 -o build/pictures/5-bus-stop.ppm
```

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-graphics/software-rasteriser test     # build and run the tests
./run computer-graphics/software-rasteriser run      # draw every sample scene to build/pictures/
./run computer-graphics/software-rasteriser run scenes/marbles.scene --preview    # draw one, in the terminal too
./run computer-graphics/software-rasteriser run --help
./run computer-graphics/software-rasteriser demo     # play a scripted session, with the pictures as text
./run computer-graphics/software-rasteriser shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. GIMP and ImageMagick open PPM files.

An OBJ file can be drawn on its own, with a camera that sees all of it. The bus stop as the three.js work exports it:

```sh
./run computer-graphics/threejs-scene shell          # in the shell: node export-obj.mjs, and then exit
./run computer-graphics/software-rasteriser run ../threejs-scene/build/bus-stop.obj
```

### Natively

In this folder, `make` builds `build/rasteriser` and `sh render.sh` draws the scenes. `make test` needs Python 3 and a compiler with
AddressSanitizer, and uses Valgrind and clang-format when they are there.

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make`, `python3` | `make && build/rasteriser scenes/bus-stop.scene` |
| macOS | the command line tools (`xcode-select --install`), Python 3 | `make && build/rasteriser scenes/bus-stop.scene` |
| Windows | MSYS2 with `mingw-w64-ucrt-x86_64-gcc` and `make`, in its UCRT64 shell | `make && build/rasteriser scenes/bus-stop.scene` |

The program was checked with GCC 14 on Debian, in the container, and not on a native install of any of the three systems.

**The same bytes elsewhere.** The tests compare the SHA-256 of 17 pictures. The program only uses operations that IEEE 754 defines to the last bit
(`+`, `-`, `*`, `/` and the square root) and has its own sine, powers and sRGB curve, so any machine with 64-bit `double` arithmetic should
draw the same bytes. Three things can change them:

- a compiler that joins a multiplication and an addition into one instruction, which the option `-ffp-contract=off` of the Makefile forbids;
- `-ffast-math`, or `/fp:fast`, which let the compiler change the order of the operations;
- the x87 unit of 32-bit processors, which has more digits than a `double`.

In the container the bytes are the same with `-O0`, `-O1` and the sanitizers, `-O2` and `-O3 -march=native`. When a checksum changes, the test says
where the picture looks different, or that nothing does and only a rounding changed.

### Example

```text
$ build/rasteriser scenes/bus-arrives.scene --samples 3 --preview 80 --no-color
build/pictures/bus-arrives.ppm: 640 x 400 pixels, 9 samples in each
      27600 triangles
       4204 outside the view
      12623 seen from behind
          1 without an area on the screen
      10772 drawn; 4 triangles were clipped
    2886933 fragments, for 1610935 pixels with something in front
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
################################################################################
####################****#############*+###*+++++++++++++++*+++++++++++**********
##############***#####+#**++==+++++++--###=.....::::.  .::::::::::::::-:+*******
######**++====++*+*###+######=+++++**--+*+-:..   ..    .     .:    .:...-+++++++
############**+-=-----:=+****++++++++==***++:......    .     ..    .::  :#######
##############*---:-=#++++%%+=+++++++==###++--------==----::.:.    .::...*######
#############+=----::***#@@@%=:-=--==-=*##++:-==-:::::::-----=.    :::::-#######
##############+----:-****###**+*****+=.--***-=-::::-++=::..+- .    :::=:*#######
################=---####@@@@@#+++****+-+=*##+####***+==-::.:..=::::=++=----==++*
########################%@@@=:::::***++*-****#############***++=-::::-==-:::::++
########################**++:::::.*#****=###########################**++=-::::::
############################:.::..*##########################################**+
############################+....:##############################################
#############################*+**###############################################
################################################################################
################################################################################
################################################################################
################################################################################
```

## Concepts

- **Homogeneous coordinates.** With a fourth number $w$, one 4x4 matrix can also move a point and prepare the perspective, which is a division.
- **Clipping before the division.** A point behind the camera has $w < 0$, and the division would put it in front. Sutherland and Hodgman cut the
  polygon with one plane after the other, in clip space, in $O(n)$ for each plane.
- **Edge functions.** The sign of a cross product says on which side of an edge a pixel is. From one pixel to the next it changes by a constant,
  so the test costs three additions.
- **The z-buffer.** Each pixel remembers the nearest depth. The triangles can come in any order, and the cost is the number of fragments.
- **Perspective-correct interpolation.** On the screen, $1/w$ and everything divided by $w$ change in a straight line; a texture coordinate does not.
  `--interpolation affine` shows the difference.
- **Phong lighting and interpolation.** The light of a point has three parts, and the normal is interpolated before the light is worked out, so that
  a highlight can be smaller than a triangle.

The full explanation, with one triangle followed by hand through all the stages, is in [The graphics pipeline](../notes/graphics-pipeline.md).

## Tests

```sh
./run computer-graphics/software-rasteriser test
```

- **Unit tests** ([tests/](tests/)), with AddressSanitizer and UBSan. The matrices, the barycentric coordinates, the interpolation and the light
  are compared with values worked out by hand; the sine, the powers and the colours, with the C library.
- **Coverage.** 3,000 random triangles cover the same pixels as a test of every pixel in exact arithmetic. In 200 random meshes that fill the screen, each
  pixel is painted once. From inside closed shapes, in 60 directions each, every pixel has one wall.
- **Clipping.** A ground that goes behind the camera is compared, at each pixel, with the point where the ray of that pixel meets it. Two triangles that
  share an edge are cut at the same point of it, to the last bit.
- **Wrong files.** 52 OBJ, MTL and scene files with a mistake are refused with the line and the reason. 400 meshes with corners up to a billion metres
  away are drawn without an overflow.
- **Pictures** ([tests/pictures_test.py](tests/pictures_test.py)). 17 pictures of 320 by 200 pixels are compared with the checksums of
  [tests/expected/pictures.txt](tests/expected/pictures.txt), with the program as it is built for use and with the one of the sanitizers. Beside each checksum
  are the mean colours of 16 by 10 blocks, which say where a picture with other bytes looks different.
- The **command line**, **Valgrind**, the format of the code and the **demo**.

After a change that is meant to change the pictures, look at them and run
`python3 tests/pictures_test.py build/rasteriser --record` in the shell of the work.

## Limitations

- There are no shadows, no reflections and no transparency: the light of a point knows nothing of the other objects. The
  [ray tracer](../ray-tracer/README.md) draws the same scenes with them, and compares its pictures with the ones of this program.
- A texture has no smaller copies and no filter. Far away its texels are skipped, and `--samples` helps only up to 8 by 8.
- `map_Kd` and the other textures of MTL files are not read, and the ambient colour `Ka` is not either: the ambient light uses the diffuse colour.
- A material name is the same in the whole scene. When two OBJ files use one name for two colours, the first one wins.
- A polygon of an OBJ file has to be convex. Faces without normals are flat, and the smoothing groups are not used.
- The corners are rounded to 1/256 of a pixel. A triangle that is thinner than that can turn over or lose its area, and then the pixels around it can be
  painted twice, or have the colour of a neighbour.
- The picture has at most 16,384 samples on each side, and the program uses one core.
- The camera cannot look straight up or straight down.

## Beyond the assignment

- **Textures with the perspective corrected**, as text inside the scene: the road and the sign of `bus-arrives.scene`, the board of `marbles.scene`.
  `--interpolation affine` draws them wrong on purpose.
- **What each stage knows**: the ten pictures of `--show`.
- **A turntable**: `--frames 36` goes around the target and writes `<scene>-000.ppm` to `<scene>-035.ppm`.
- **Supersampling**: `--samples N` draws N by N samples in each pixel and mixes their light.
- **A scene format** with groups, materials, textures and files inside files, with errors that say the line.
- **A preview in the terminal**, in colours or with characters, and BMP files.
- **The time of each stage**: `--timing 41` prints the table below.

| Stage | `bus-stop`, 1 sample | `bus-arrives`, 9 samples |
|---|---|---|
| 1. transform the vertices | 1.0 ms | 1.5 ms |
| 2. clip and cull | 4.0 ms | 5.2 ms |
| 3. rasterise | 5.0 ms | 63 ms |
| 4. shade | 24 ms | 199 ms |
| 5. mix the samples | 4.6 ms | 7.9 ms |
| 6. write the file | 9.2 ms | 9.8 ms |
| all of them | 49 ms | 288 ms |

Both are pictures of 640 by 400 pixels, measured in the container of Docker Desktop on Windows, on one core of an Intel Core i7-13620H that was also busy
with other work: the medians of 41 and of 21 runs. The first two stages cost by the triangle, and the other ones by the sample.

## References

- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. A K Peters, 2009; GORTLER, S. J. Foundations of 3D computer graphics. MIT Press,
  2012; HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014.
- PHONG, B. T. Illumination for computer generated pictures. Communications of the ACM, 1975; SUTHERLAND, I. E.; HODGMAN, G. W. Reentrant polygon
  clipping. Communications of the ACM, 1974; PINEDA, J. A parallel algorithm for polygon rasterization. SIGGRAPH, 1988.

The details are in the [computer graphics references](../../docs/references/computer-graphics.md).
