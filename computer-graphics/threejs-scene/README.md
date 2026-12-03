**English** · [Português](README.pt-BR.md)

# The bus stop

A 3D scene in the browser, built with three.js: a bus stop in the desert, where a boulder, a cactus, a snowman on holiday and
a barrel wait for a bus. Everything in it is made of spheres, cylinders and boxes, and the sand is computed, so the page loads no
model and no picture. It shows the pieces of a real-time scene: a scene graph, a perspective camera, lights and shadows,
animations and a render loop.

| | |
|---|---|
| Area | [Computer graphics](../README.md) |
| Language and tools | JavaScript (ES modules), three.js 0.187.0 (release r187) with its OrbitControls, lil-gui and stats modules; `node:test`, Chromium, prettier, eslint and html-validate |
| Runs in | `node`, with the `web` service; a browser with WebGL 2 to show it |

## What it asks

The work builds a scene that a person can move around in and play with, from a clean checkout:

- a scene with a sky, a ground with a texture, a scenery and four characters, each placed, scaled and turned;
- a light from the sky and a light from the sun;
- a camera that orbits a target with the mouse and never goes below it, and keys that move the target;
- a panel that plays the animations of one character and rolls another;
- a picture that follows the size of the window;
- no file of others but three.js, in a fixed version that does not come from the internet when the page opens.

## Contents

| File | What it holds |
|---|---|
| [index.html](index.html), [style.css](style.css) | the page, with the import map that says where three.js is |
| [script.js](script.js) | the scene: `init()` builds it, `createGUI()` makes the panel, `walk()` moves the target with the keys, `onWindowResize()` follows the window and `animate()` draws each frame |
| [objects.js](objects.js) | the objects and the moves of the cactus, as plain data |
| [build-objects.js](build-objects.js) | turns that data into three.js groups, meshes and animation clips |
| [sand.js](sand.js) | computes the texture of the ground |
| [export-obj.mjs](export-obj.mjs) | writes the objects as triangles, in an OBJ file |
| [export-scene.mjs](export-scene.mjs) | writes the objects as the [software rasteriser](../software-rasteriser/README.md) reads them |
| [package.json](package.json), [package-lock.json](package-lock.json), [copy-three.sh](copy-three.sh) | the version and the checksum of three.js, and the copy of its files to `build/three/` |
| [three-in-node.mjs](three-in-node.mjs), [tests/](tests/) | three.js for Node.js, the tests and the demo |

### The objects

| Object | What it is made of | What it does |
|---|---|---|
| bus stop | boxes and cylinders: a floor, four posts, a roof, a glass, a bench and a sign with a clock without hands | nothing, like the bus |
| boulder | two spheres with few faces, and eyes | was here first |
| cactus | cylinders with round ends, two arms, eyes and a flower | waves, hops and looks for the bus |
| snowman | three spheres, a cone for the nose, sunglasses, a straw hat and a puddle | melts, too slowly to be seen |
| barrel | two cylinders that are wider in the middle, four hoops and a cork | rolls about x, y and z |
| dunes | four stretched spheres, half in the ground | hide the end of the world, with the help of the fog |
| ground | a plane of 200 by 200 metres, with the computed sand 80 times in each direction | |

The objects, their colours and the texture are of this work, under the licence of the repository. three.js is under the MIT License. It
is not in the repository: it comes from [npm](https://www.npmjs.com/package/three/v/0.187.0), checked by the SHA-512 of the lock file, and
its licence is copied next to it.

### Lights and camera

| | |
|---|---|
| `HemisphereLight` | white from above and the colour of sand from below, strength 1.6 |
| `DirectionalLight` | the sun, `0xfff4dd`, strength 2.6, at the place of the hour chosen in the panel, with shadows |
| `PerspectiveCamera` | angle of view 45°, from 0.1 to 200 metres, at (7.3, 4, 10.5), looking at (0.9, 1.1, 0) |
| `Fog` | from 30 to 95 metres, in the colour of the sky |

### Controls

| Input | What it does |
|---|---|
| mouse drag, wheel | orbit the camera around the target, and zoom |
| W, S, A, D | walk forwards, backwards, left and right, 4 metres a second |
| E, Q | go up and down |
| "Cactus" | play one of its moves; "Static Pose" stops it |
| "Barrel roll" | turn the barrel about x, y or z, 3 radians a second |
| "Lights" | the hour of the day, the strength of the sun and of the sky, and the shadows |
| "Materials" | wireframe, and flat shading |
| "Back to the first view" | put the camera where it was |

In the console of the browser, `busStop` has the scene, the camera and the rest: try
`busStop.scene.getObjectByName("snowman").scale.y = 0.4`.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-graphics/threejs-scene run      # check that the page loads and print its address
./run computer-graphics/threejs-scene test     # check the files, the objects, and the page in a browser
./run computer-graphics/threejs-scene demo     # play a scripted session, with the pictures as text
./run computer-graphics/threejs-scene shell    # open a shell in the same image
./run --stop-services                          # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The page needs no internet access: the build copies three.js from
the image to `build/three/`, and the web service serves it.

The OBJ file comes from the shell of the work: `node export-obj.mjs` writes `bus-stop.obj` and `bus-stop.mtl` to `build/`.
`node export-scene.mjs` writes the objects to the scene of the [software rasteriser](../software-rasteriser/README.md); run it after a change to
`objects.js`, or the tests complain.

### Natively

With Node.js 22.15 or newer, in this folder, `npm ci` downloads three.js and `sh copy-three.sh` copies what the page loads. The page is
made of ES modules, which a browser does not load from a file, so serve the repository over HTTP and open
<http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html>.

| System | Requirements | Serve the page, from the root of the repository |
|---|---|---|
| Linux | Node.js, Python 3 and a browser | `python3 -m http.server 8000` |
| macOS | Node.js, Python 3 (`brew install node python`) and a browser | `python3 -m http.server 8000` |
| Windows | Node.js and Python 3 from their sites, a browser, and Git Bash for the script | `py -m http.server 8000` |

With Chromium installed, the tests run against that server, in this folder:

```sh
CHROMIUM=chromium SCENE_URL=http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html node --test tests/*.test.mjs
```

The scripts were checked inside the container, with Node.js 26 and Chromium 156, and not on a native install.

### Example

The first picture of the demo:

```text
                                                                                        %.........
                                                                          ........................
                                  .....................            ...............................
  .                       %.......................................................................
  ........:::::::::::::%%%........................................................................
  ...........%.%%%%...................================.........OOO................................
  .........................................:::%.............|..OOO................................
  .................................&&......:::::::::::::::::%::||.................................
  ..............................&.&&&&.&...::::..===.:::::::::%=|O................................
  ..........................%%%%&%&|&&.&......::=%O%::::::::::OOOO................................
  .........................%%%%%%%&&&&..%%%%%||.OOOO%#####...%:|..................................
  ..........................#%|%%||&&&&%%%%%%%%%%%%%%%%%%%|%.%..|..................................
  ................................&&&&.........OOOOOOO%%%#####%%..................................
  ............................................:%%OOO%....#####....................................
  ............................................          .#####....................................
  .......................................................|####....................................

  ' ' sky   . sand   & cactus   O snow   % stone   # wood   = red   : glass and water   | iron and coal
```

## Concepts

- **The scene graph.** Each object is a tree of groups and meshes. The arm of the cactus turns in the frame of its shoulder, and goes
  along when the body hops.
- **The perspective camera.** A vertical angle of view of 45°, the aspect of the window, and a near and a far plane; a change of the
  window updates the aspect and the projection matrix.
- **Lambert shading.** A surface gives back its colour times the light that arrives, by the cosine between its normal and the light. A
  test compares that formula with a pixel of the screen.
- **Textures.** The sand is a picture of 128 by 128 pixels that repeats without a seam, with smaller copies for what is far away.
- **The render loop.** `animate()` runs before each repaint, and everything moves by the seconds that passed, so that the speed is the same
  on every display.
- **Keyframes and orbit controls.** The moves of the cactus are positions and rotations at some instants, interpolated between them. The
  camera moves on a sphere around its target.

The full explanation is in [Scenes in three.js](../notes/three-js-scenes.md), with the worked numbers of this scene.

## Tests

```sh
./run computer-graphics/threejs-scene test
```

- **The files.** prettier, eslint, html-validate and csstree-validator, compared with
  [../tests/expected/threejs-scene](../tests/expected/threejs-scene/).
- **The objects**, without a browser ([tests/objects.test.mjs](tests/objects.test.mjs)): the version of three.js is the one of the lock file, the
  objects stand on the ground, each action ends as it began, the sand has no seam, and the OBJ file has closed shapes that face outwards,
  with the volumes of the formulas.
- **The page in a browser** ([tests/page.test.mjs](tests/page.test.mjs)): Chromium opens it from the web service. Every request is answered by that
  server, and the console stays empty. The canvas is not blank: it has the sky, the sand and more than 5,000 colours, and the picture
  changes when each object is hidden. A grey plate has the colour that the Lambert formula gives. The panel, the keys, the mouse and the window
  do what the tables above say.
- **The demo** plays to the end, and stops with an error when a step does not do what it says.

Chromium runs without a window and draws on the processor. [tests/browser.mjs](tests/browser.mjs) talks to it with what Node.js already has.
A failure prints the test and what was found.

## Limitations

- The browser tests ran in Chromium with its software renderer. They do not say how the scene looks, or how fast it is, on a graphics
  card, in Firefox or in Safari.
- In Chromium without a graphics card, the canvas is not drawn in the mirror image of an opaque panel over it. The panel is a little
  transparent, and then it is.
- The sand has ripples painted on it, and its surface is flat.
- Only the sun gives shadows, and only within 9 metres of the middle of the scene.
- A key that goes down and up between two frames does nothing.
- There are no touch controls for walking.

## Beyond the assignment

- **A panel for the lights and the materials**: the hour moves the sun, and wireframe shows the triangles.
- **A frame-rate counter**, in the corner; a click on it shows the milliseconds of a frame, and then the memory.
- **Shadows**, which the panel turns off.
- **The scene as data and as an OBJ file**: [objects.js](objects.js) does not know three.js, and the OBJ file has the triangles, the normals and the
  colours, for a program that draws them by itself, such as the
  [software rasteriser](../software-rasteriser/README.md).
- **A demo in text**: each picture of the browser becomes 96 by 27 characters, or blocks of colour in a terminal that has them.

## Credits

- The panel that plays animations follows the example `webgl_animation_skinning_morph` of three.js r110, and the repeated ground and the limit
  of the orbit follow the example `webgl_animation_cloth`; both examples are by the three.js authors, under the
  [MIT License](https://github.com/mrdoob/three.js/blob/r110/LICENSE).

## References

- Documentation and examples of three.js; SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. A K Peters, 2009; ANGEL, E.;
  SHREINER, D. Interactive computer graphics. 6. ed. Addison-Wesley, 2012. See
  [computer graphics references](../../docs/references/computer-graphics.md).
