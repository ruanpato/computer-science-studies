**English** · [Português](README.pt-BR.md)

# Ray tracer

A program in C that draws a scene by following rays of light backwards, from the eye through each pixel, with shadows, mirrors and glass. It reads the scenes of the
[software rasteriser](../software-rasteriser/README.md) and uses its vectors, its light and its picture files, so the same scene can be drawn in both ways and the pictures compared pixel by pixel.

| | |
|---|---|
| Area | [Computer graphics](../README.md) |
| Language and tools | C11 with its standard library and POSIX threads, Make; Python 3 for one test |
| Runs in | `c-cpp` |

## What it asks

The work draws with rays what the rasteriser draws with triangles, and what it cannot draw:

- a ray from the camera through each pixel, and where it meets spheres and planes;
- Phong lighting, with a ray to each light that says whether the point is in the shadow;
- reflections by recursion, with a limit;
- smooth borders, with many rays in a pixel;
- the vectors and the PPM writer of the rasteriser, without a copy;
- the same scene in both programs, with the results and the times side by side.

## Contents

| File | What it holds |
|---|---|
| [src/ray.h](src/ray.h) | a ray, and where it meets a sphere, a plane, a triangle and a box |
| [src/tree.h](src/tree.h) | the shapes of a scene in a tree of boxes, and the search for what a ray meets first |
| [src/tracer.h](src/tracer.h) | the camera, the shadows, the mirrors, the glass and the threads |
| [src/compare.h](src/compare.h) | how far two pictures are from each other |
| [src/main.c](src/main.c) | the options and the program |
| [scenes/](scenes/) | the sample scenes |
| [render.sh](render.sh), [demo.sh](demo.sh) | draw every scene; play the demo |

Everything in [software-rasteriser/src](../software-rasteriser/src/), without its `main.c`, is compiled into this program too: the maths, the reader of scenes and OBJ files, Phong lighting, the picture and the common
options. The rasteriser itself is there for `--compare`.

### The scenes

| Scene | What is in it |
|---|---|
| [mirage.scene](scenes/mirage.scene) | the bus stop of the rasteriser with a lake in front of it, which is a mirror. There is no lake in this desert |
| [glass.scene](scenes/glass.scene) | a ball of glass that turns the board upside down, one of steel, a red pane with a red shadow, and three balls that do nothing |
| [two-mirrors.scene](scenes/two-mirrors.scene) | the snowman tries a hat on between two mirrors, and sees a queue |
| [one-ray.scene](scenes/one-ray.scene) | the ball of the [note on ray tracing](../notes/ray-tracing.md), where one ray is followed by hand |

The program also draws the [scenes of the rasteriser](../software-rasteriser/scenes/), with shadows. The format is the same, described at the start of [scene.h](../software-rasteriser/src/scene.h). Two words of a material are for
rays, and the rasteriser draws the colour of the material in their place: `mirror 0.8` gives back 80% of the light that comes, and `glass 1.5` is transparent with this index of refraction.

## How it draws

```mermaid
flowchart TD
    A[a ray through the pixel] --> B{what does it<br>meet first?}
    B -->|nothing| C[the background]
    B -->|a surface| D[a ray to each light:<br>is anything in the way?]
    D --> E[Phong lighting<br>with the lights that arrive]
    E -->|mirror| F[a ray in the<br>mirror direction]
    E -->|glass| G[a ray that is reflected and<br>one that goes through]
    F --> B
    G --> B
```

The commands run from the root of the repository, and the pictures go to `build/pictures/` in the folder of the work, which Git ignores. Give the output a name that ends with `.bmp` for a file that Windows opens.

### 1. What the ray meets

A **sphere** and a **plane** are exact. The ray goes into the frame of the object through the inverse of its matrix, where every sphere is a sphere about the origin and every plane is $y = 0$, and the distance $t$
is the same there. Boxes, cylinders and OBJ files are **triangles**, and the ray meets them by the edge functions of the rasteriser, seen along the ray. Two triangles that share an edge leave no gap.

A tree of boxes keeps the number of questions small: among the 26,768 triangles of the bus stop, a ray asks 2.9 triangles and 23.5 boxes on average. The picture of `--show work` is lighter where a pixel asked more.

```sh
./run computer-graphics/ray-tracer run scenes/mirage.scene --show work -o build/pictures/1-work.ppm
```

### 2. Shadows

From each point a ray goes to each light. It ends at the lamp, so what is behind the lamp does not count. What is opaque hides the light, and glass gives it its colour.

```sh
./run computer-graphics/ray-tracer run ../software-rasteriser/scenes/marbles.scene -o build/pictures/2-shadows.ppm
./run computer-graphics/ray-tracer run ../software-rasteriser/scenes/marbles.scene --no-shadows -o build/pictures/2-no-shadows.ppm
./run computer-graphics/ray-tracer run ../software-rasteriser/scenes/marbles.scene --no-offset -o build/pictures/2-spots.ppm
```

**The first step of a ray.** The point where a ray starts was rounded, and can be a little behind its own surface, which then hides the light from itself. So each new ray starts $10^{-9} (1 + |\mathbf{p}|)$ out of the surface, along
its normal. The third command leaves this step out: the balls get spots, and the board gets dark lines.

### 3. Mirrors and glass

A mirror mixes its own colour with what the ray in the mirror direction sees, and that ray can meet another mirror. At glass the ray becomes two: the law of Snell gives the direction of the one that goes through, and the equations of
Fresnel say how much of the light each one has. After `--bounces` of them, 6 when nothing is said, a mirror or glass shows its own colour as if it were painted.

```sh
./run computer-graphics/ray-tracer run scenes/two-mirrors.scene --bounces 1 -o build/pictures/3-one-bounce.ppm
./run computer-graphics/ray-tracer run scenes/two-mirrors.scene --bounces 16 -o build/pictures/3-many-bounces.ppm
./run computer-graphics/ray-tracer run scenes/glass.scene -o build/pictures/3-glass.ppm
```

### 4. Smooth borders

`--samples 3` follows 3 by 3 rays in each pixel, at the places where the rasteriser has its samples, and mixes their light.

```sh
./run computer-graphics/ray-tracer run scenes/glass.scene --samples 3 -o build/pictures/4-smooth.ppm
```

### 5. Threads

The threads take the rows of the picture one by one, and each pixel is written by one of them. The picture has the same bytes with any number of threads, and so do the counts that the program prints.

## The same scene in both programs

The scenes of the rasteriser are drawn as they are, spheres and planes as exact shapes and the rest as triangles. `--compare` draws the scene with the rasteriser, and then with rays, in four steps that each add one thing. It counts the pixels with a
colour that is more than 1 level of 255 away from the one of the rasteriser.

```sh
./run computer-graphics/ray-tracer run ../software-rasteriser/scenes/bus-stop.scene --compare --timing 21 --threads 1
./run computer-graphics/ray-tracer run scenes/glass.scene --compare --timing 21 --threads 1
```

| 640 by 400 pixels, 1 sample | `bus-stop` differs in | 1 thread | 16 threads | `glass` differs in | 1 thread | 16 threads |
|---|---|---|---|---|---|---|
| the rasteriser | | 22 ms | | | 17 ms | |
| rays, the same triangles | 9 pixels | 64 ms | 19 ms | 2 pixels | 38 ms | 7 ms |
| and exact spheres and planes | 2,129 (0.83%) | 63 ms | 8 ms | 3,600 (1.41%) | 45 ms | 5 ms |
| and shadows | 11,866 (4.64%) | 88 ms | 12 ms | 14,997 (5.86%) | 66 ms | 7 ms |
| and mirrors and glass | 11,866 (4.64%) | 88 ms | 11 ms | 63,226 (24.70%) | 244 ms | 26 ms |

**Why the pictures differ.**

- **The same triangles: a few pixels.** Both programs look at the middle of a pixel, and both have the right answer for their triangles. The triangles are not quite the same: the rasteriser rounds the corners to 1/256 of a pixel, and a ray does not. The pixels
  that differ have their middle on the outline of something, or on the line where two things meet.
- **Exact shapes: outlines and highlights.** The rasteriser draws a sphere with flat pieces, and its outline has corners. The boulder of the bus stop has few faces and becomes a smooth egg. Inside, the normals of the corners are mixed in a straight line, which is
  nearly the normal of the sphere and not quite.
- **Shadows.** The light of a point in the rasteriser knows nothing of the other objects. This is the largest difference that one sees in the bus stop.
- **Mirrors and glass.** The rasteriser draws the colour of the material. The steel ball is grey paint there.

**Why the times differ.** The rasteriser visits each triangle once, and finds the pixels from there; with rays, each pixel searches the tree. For one look at a scene of this size the rasteriser is faster. The ray tracer pays again for each light, each bounce and each sample.
With the exact shapes and 16 threads it has less to build and more hands, and takes about half of the time of the rasteriser, which has one thread, with the shadows included.

The times are the medians of 21 runs, with the tree built each time and no file written, in the container of Docker Desktop on Windows, on an Intel Core i7-13620H with 16 logical processors that was also busy with a little other work.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-graphics/ray-tracer test     # build and run the tests
./run computer-graphics/ray-tracer run      # draw every sample scene of both works to build/pictures/
./run computer-graphics/ray-tracer run scenes/mirage.scene --preview    # draw one, in the terminal too
./run computer-graphics/ray-tracer run --help
./run computer-graphics/ray-tracer demo     # play a scripted session, with the pictures as text
./run computer-graphics/ray-tracer shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. GIMP and ImageMagick open PPM files.

### Natively

In this folder, `make` builds `build/tracer` and `sh render.sh` draws the scenes. `make test` needs Python 3 and a compiler with AddressSanitizer, and uses Valgrind and clang-format when they are there.

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make`, `python3` | `make && build/tracer scenes/mirage.scene` |
| macOS | the command line tools (`xcode-select --install`), Python 3 | `make && build/tracer scenes/mirage.scene` |
| Windows | MSYS2 with `mingw-w64-ucrt-x86_64-gcc` and `make`, in its UCRT64 shell | `make && build/tracer scenes/mirage.scene` |

The program was checked with GCC 14 on Debian, in the container, and not on a native install of any of the three systems.

**The same bytes elsewhere.** The tests compare the SHA-256 of 10 pictures. As in the rasteriser, the program only uses operations that IEEE 754 defines to the last bit, and the README there says
[what can change them](../software-rasteriser/README.md#natively): an instruction that joins a multiplication and an addition, which the Makefile forbids, `-ffast-math`, and the x87 unit of 32-bit processors. In the container the
bytes are the same with `-O0`, `-O1`, `-O2` and `-O3 -march=native`, with the sanitizers, and with any number of threads.

### Example

```text
$ build/tracer scenes/mirage.scene --samples 3 --preview 80 --no-color
build/pictures/mirage.ppm: 640 x 400 pixels, 9 samples in each
          28 exact spheres and planes, and 2924 triangles
        2295 boxes around them, in a tree 16 levels deep
     2304000 rays from the camera, 1724605 to the lights, 598460 reflected, 0 refracted
        25.7 boxes and 9.6 shapes asked for each ray
********************************************************************************
********************************************************************************
********************************************************************************
********************************************************************************
********************************************************************************
************************************************************************########
*******************************************************************#############
*******************######*+++=============---------=###*************************
********************######*++#**=****************-**++**************************
*##########+++++++*******=--+***=:::::-=++-------.--***#*+++++++++++++++++++++++
**####################+-*-=:+:**=:::::::==:::::::.:=#####******************+++++
##################**++=:-.::=:*#+----:=%@@+::::::.==++##########################
#################=------::::=***=** =++*##*===::-:-===##########################
#################*:.... .:::=++++++=+#@@@@@%++:  ...-=##########################
######################***===+#####**+=+*******+ ....==##########################
##################****##############***+++**#*+.    **##########################
***********************++:--=****+++*#########**+==+############################
***********************-=-----=*==++=+##%%*==++++**#############################
***********************=+=-----.....::=**#+++++.::::=+**########################
*************************+=-:..........+#*......:::-##**********################
###****************************++==--::--=:........-+*****************##########
########*********************************++=--:....-++**********************####
##############************************************+**#**************************
#####################***********************************************************
##############################**************************************************
```

## Concepts

- **A ray is a question about one number.** The points of a ray are $`\mathbf{o} + t\,\mathbf{d}`$. The shape gives an equation in $t$, and the smallest positive answer is what is seen.
- **Digits.** For a small sphere far away, the formula of school subtracts two large numbers that are nearly equal. The program uses the point of the ray that is nearest to the middle, and a marble 100 kilometres away is round.
- **Watertight triangles.** Every triangle puts a shared corner at the same place, so the signs on the two sides of an edge are opposite to the last bit.
- **A tree of boxes.** A ray that misses a box is done with all that is in it. The surfaces of the boxes say where to split. A search costs about $O(\log n)$, and building the tree $O(n \log n)$.
- **The tree of rays.** Shadows, mirrors and glass are the same function with another ray. With glass on both ways, $b$ bounces can cost $2^b$ rays.
- **Work that is easy to share.** No ray needs another one. The threads only share the number of the next row.

The full explanation, with a ray followed by hand from the eye to the shadow of the ball, is in [Ray tracing](../notes/ray-tracing.md).

## Tests

```sh
./run computer-graphics/ray-tracer test
```

- **Unit tests** ([tests/](tests/)), with AddressSanitizer and UBSan. Where a ray meets a sphere, a plane, a triangle and a box is compared with cases worked out by hand, and so are the edges of the shadows, the light of two mirrors face to face, the laws of Snell and Fresnel
  and a pane of glass that moves a ray to the side.
- **No gaps.** 200,000 rays to the edge between two triangles meet one of them, and from inside each of 4 closed meshes 30,000 rays, many of them to the corners, all find a wall.
- **The tree** finds the same as asking every shape, for 20,000 rays and for 30,000 that go along the side of a box.
- **No spots.** The points of a ground and of two spheres that are in the sun have all of its light. The same test without the small first step has to fail in more than a tenth of them. Near the point where a ball touches the ground it is dark.
- **The rasteriser.** With the same triangles and no shadows, all but 1 pixel in 1,000 are the ones of the rasteriser.
- **Threads.** 1, 2, 3, 8 and 32 threads draw the same picture to the last bit, and Helgrind looks for data races.
- **Pictures.** 10 pictures of 320 by 200 pixels are compared with the checksums of [tests/expected/pictures.txt](tests/expected/pictures.txt) by the [test of the rasteriser](../software-rasteriser/tests/pictures_test.py), with the program as it is built for use
  and with the one of the sanitizers.
- The **command line**, **Valgrind**, the format of the code and the **demo**.

After a change that is meant to change the pictures, look at them and run
`python3 ../software-rasteriser/tests/pictures_test.py build/tracer --record` in the shell of the work.

## Limitations

- Each light is one point, so the shadows have hard borders.
- Glass does not gather light: there is no bright spot under the ball, and a ray to a light goes through glass in a straight line. A light that shines through a mirror does not exist either.
- Glass is taken to be in the air. A bubble inside glass, or two glass things that share a wall, get the wrong angle between them. What is glass needs an inside, so a plane of glass is no good pane; use a thin box.
- The share of `mirror` is the same at every angle, and a material with `glass` does not use it.
- A sphere with a texture is drawn with its triangles, because its exact shape has no texture coordinates.
- On a smooth mesh with few triangles the border of the shadow has steps, because the triangles are flat for the shadow and round for the light.
- The colour of the glass is applied at each surface, and not by the length of the way inside it, so a thick piece is as dark as a thin one.
- The tree is built by one thread, and for each picture again.

## Beyond the assignment

- **Triangle meshes**, with a tree of boxes: the bus stop, the bus from an OBJ file, cylinders and boxes, and any OBJ file with `./run computer-graphics/ray-tracer run FILE.obj`.
- **Refraction**, with total reflection and coloured shadows.
- **Threads**, with the speedup below.
- **`--compare`**, which says what each part of the picture changes, and how long it takes.
- **`--show work`** and **`--no-offset`**, which show the tree at work and what goes wrong without the first step.
- **The options of the rasteriser**: a turntable with `--frames`, the preview in the terminal, BMP files.

| Threads, 9 samples in each pixel | `glass` | Speedup | `mirage` | Speedup |
|---|---|---|---|---|
| 1 | 2,122 ms | 1.0 | 1,231 ms | 1.0 |
| 2 | 1,054 ms | 2.0 | 627 ms | 2.0 |
| 4 | 538 ms | 3.9 | 349 ms | 3.5 |
| 8 | 329 ms | 6.5 | 269 ms | 4.6 |
| 16 | 261 ms | 8.1 | 208 ms | 5.9 |

These are the medians of 15 runs of `--samples 3 --timing 15 --threads N`, only for the stage that follows the rays, on the same machine. The processor has 6 fast cores with two threads each and 4 slow ones, so after 6 threads each new one adds less.

## References

- WHITTED, T. An improved illumination model for shaded display. Communications of the ACM, 1980.
- WOOP, S.; BENTHIN, C.; WALD, I. Watertight ray/triangle intersection. Journal of Computer Graphics Techniques, 2013; GOLDSMITH, J.; SALMON, J. Automatic creation of object hierarchies for ray tracing. IEEE Computer Graphics
  and Applications, 1987; WALD, I. On fast construction of SAH-based bounding volume hierarchies. IEEE Symposium on Interactive Ray Tracing, 2007.
- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. A K Peters, 2009; HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014.

The details are in the [computer graphics references](../../docs/references/computer-graphics.md).
