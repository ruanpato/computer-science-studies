**English** · [Português](README.pt-BR.md)

# Computer graphics

Real-time 3D in the browser with three.js: a bus stop in the desert made of simple shapes, with lights, a panel and keys that
move the camera, and two study pages from 2019, a spinning cube and a group of meshes. Then the same bus stop without a graphics
library: a rasteriser in C that does what the graphics card does, and a ray tracer that draws the same scenes with shadows, mirrors and
glass. Each folder below is a work of its own, with its README, its tests and a command that runs it.

| Work | What it shows | Runs in |
|---|---|---|
| [threejs-scene](threejs-scene/README.md) | a scene of spheres, cylinders and boxes, with a computed texture, shadows, a panel that plays the moves of a cactus and rolls a barrel, and keys that walk; tests that look at what a browser draws | `node`, with the `web` service |
| [software-rasteriser](software-rasteriser/README.md) | triangles drawn in C without a graphics library: matrices, clipping, a z-buffer, textures with the perspective corrected, Phong lighting and an OBJ reader, with a picture of what each stage knows; pictures compared by checksum | `c-cpp` |
| [ray-tracer](ray-tracer/README.md) | the scenes of the rasteriser drawn by following rays of light: exact spheres and planes, meshes in a tree of boxes, shadows, mirrors, glass and threads; both programs compared pixel by pixel, with the times | `c-cpp` |
| [threejs-basics](threejs-basics/README.md) | a cube that turns a little every frame, and a group that gets two meshes, hides one and removes it | `node`, with the `web` service |

The scene uses a fixed version of three.js, which the build copies from the image, so it opens without internet access. The study pages
load three.js from an address that no longer answers, so they draw nothing, and their tests run them without a browser.

From the root of the repository:

```sh
./run computer-graphics/threejs-scene test    # start the web service and check the scene
./run computer-graphics/threejs-scene run     # check that its page loads and print its address
./run --stop-services                         # stop the service when done
./run computer-graphics/software-rasteriser run     # draw the sample scenes as PPM files
./run computer-graphics/software-rasteriser demo    # play a scripted session, with the pictures as text
./run computer-graphics/ray-tracer run              # draw them again with rays, and four scenes more
./run computer-graphics/ray-tracer demo             # shadows, mirrors and glass, one at a time, as text
```

While the `web` service runs, the pages are at <http://127.0.0.1:8080/computer-graphics/>. It serves the
whole repository read-only, and only on this machine. On Windows PowerShell, use `.\run.ps1` with the same
arguments.

The full explanation is in three notes. [Scenes in three.js](notes/three-js-scenes.md) has the scene graph and its
matrices, shapes and textures, the perspective camera, Lambert shading with the two lights of the scene, the render loop,
animations and orbit controls. [The graphics pipeline](notes/graphics-pipeline.md) follows one triangle by hand from its vertices to
its pixels: projection, clipping, coverage, the z-buffer, perspective-correct interpolation and Phong lighting. [Ray tracing](notes/ray-tracing.md)
follows one ray by hand from the eye to the shadow of a ball, and goes on to mirrors, glass and the tree of boxes. The books, the papers and the documentation they
cite are in the
[computer graphics references](../docs/references/computer-graphics.md).

## Shared tests

The works in three.js share the scripts in [tests](tests/); the `work.toml` of each work calls
[tests/run-tests.sh](tests/run-tests.sh) with its folder, and [tests/open.sh](tests/open.sh) to open it.

| Script | What it does |
|---|---|
| [tests/run-tests.sh](tests/run-tests.sh) | runs every check of one work; most compare what they print with `tests/expected/<work>/`, and `--record` writes those files. For the scene it also runs the tests of the [work itself](threejs-scene/README.md#tests), in a browser |
| [tests/trace.mjs](tests/trace.mjs) | runs a study script under Node.js with three.js and the page replaced by recorders, and prints every object it creates, property it sets and method it calls |
| [tests/served.mjs](tests/served.mjs) | loads each page of a work from the web service, with the local files it references; files on other sites are listed and not requested |
| [tests/open.sh](tests/open.sh) | checks that the pages of one work load and prints their addresses |

`run-tests.sh` also checks the format with prettier, the scripts with the rules of
[eslint.config.js](eslint.config.js) and the pages with html-validate, in the standard rules of
[.htmlvalidate.json](.htmlvalidate.json). A trace shows what a script asks of three.js, not what a browser
draws, and its stand-ins answer every question, so a trace says nothing about the version of three.js.

### Natively

The scene is made of ES modules, which browsers do not load from a file: serve the repository over HTTP. From
its root:

| System | Requirements | Serve the pages |
|---|---|---|
| Linux | Python 3 | `python3 -m http.server 8000` |
| macOS | Python 3 (`brew install python`) | `python3 -m http.server 8000` |
| Windows | Python 3 from [python.org](https://www.python.org/downloads/), with the `py` launcher | `py -m http.server 8000` |

Then open <http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html>, after the two commands that the
[README of the scene](threejs-scene/README.md#natively) gives for three.js. With Node.js installed, in this folder, `node tests/served.mjs threejs-scene
http://127.0.0.1:8000` checks the pages against that server, and
`node tests/trace.mjs script threejs-basics/learning-0.js` prints the trace of a study page. The format and lint
checks need the tools of the [node image](../containers/node/web-tools/package.json): in this folder,
`npm ci --prefix ../containers/node/web-tools`, then, with `../containers/node/web-tools/node_modules/.bin`
on the `PATH`, `prettier --check threejs-scene` and `eslint threejs-scene/script.js`. These commands were
checked inside the container images, and not on macOS or Windows.
