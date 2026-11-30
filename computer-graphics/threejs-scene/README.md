**English** · [Português](README.pt-BR.md)

# three.js scene

A 3D scene in the browser, built with three.js: a sky, a large ground, a scenery and four characters
(SpongeBob, Pickle Rick, Fat Psyduck and Mew), lit by two lights and seen through a camera that orbits a
point the keyboard moves. A GUI plays the animations of Mew and rolls Pickle Rick about three axes. It shows
the pieces of a real-time scene: a scene graph, a perspective camera, lights, loaded glTF models and a
render loop.

| | |
|---|---|
| Area | [Computer graphics](../README.md) |
| Language and tools | JavaScript (an ES module), three.js r110 with its GLTFLoader, OrbitControls and dat.gui; prettier, eslint and html-validate |
| Runs in | `node`, with the `web` service; a browser with internet access to show it |

## What it asks

The work builds a scene that a person can move around in and play with:

- a scene with a background colour, a hemisphere light and a directional light, and a textured ground;
- five glTF models loaded from files, each placed, scaled and turned;
- a camera that orbits a target with the mouse and never goes below it, and keys that move the target;
- a GUI that plays the animations of one model and spins another;
- a picture that follows the size of the window.

## Contents

| File | What it holds |
|---|---|
| [index.html](index.html) | the page: its stylesheet, four classic scripts (three.js twice, tween.js and stats.js) and the module `script.js` |
| [script.js](script.js) | the scene: `init()` builds it, `createGUI()` makes the GUI once Mew has loaded, `onDocumentKeyDown()` moves the target, `onWindowResize()` follows the window and `animate()` draws each frame |
| [style.css](style.css) | the margins and colours of the page |

### Controls

| Input | What it does |
|---|---|
| mouse drag, wheel | orbit the camera around the target, and zoom |
| W, S | move the target 2 units along $+z$ and $-z$ |
| A, D | move the target 2 units along $-x$ and $+x$ |
| Shift, Ctrl | move the target 2 units up and down |
| GUI "mew Actions" | play an animation of Mew; "Static Pose" stops them all |
| GUI "Pickle Roll" | turn Pickle Rick 0.1 radian per frame about x, y or z |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-graphics/threejs-scene test     # start the web service and check the scene
./run computer-graphics/threejs-scene run      # check that the page loads and print its address
./run --stop-services                          # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The page loads three.js from the internet,
so the browser that opens the address needs internet access; the container does not.

### Natively

The page is an ES module, which a browser does not load from a file: serve the repository over HTTP and
open <http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html>.

| System | Requirements | Serve the page, from the root of the repository |
|---|---|---|
| Linux | Python 3 and a browser | `python3 -m http.server 8000` |
| macOS | Python 3 (`brew install python`) and a browser | `python3 -m http.server 8000` |
| Windows | Python 3 from [python.org](https://www.python.org/downloads/) and a browser | `py -m http.server 8000` |

To run the checks natively, see [the README of the area](../README.md#natively).

### Example

```text
$ ./run computer-graphics/threejs-scene run
The pages of threejs-scene are served; open them in a browser:
  http://127.0.0.1:8080/computer-graphics/threejs-scene/index.html
./run --stop-services stops the web service.
```

At that address the page shows a black picture: the camera looks down at the ground, whose texture is
missing. Dragging the mouse up turns the camera towards the horizon, and the sky shows, in the colour
`0x87ceeb`. The models and the GUI do not appear, since their files are missing.

## Concepts

- **The scene graph.** Lights, the ground and each model are children of one `Scene`; each has a position,
  a rotation and a scale, composed into a matrix. The ground is a plane turned $-\pi/2$ about x to face up.
- **The perspective camera.** A vertical angle of view of 45°, the aspect of the window, and near and far
  planes at 1 and 50000; a change of the window updates the aspect and the projection matrix.
- **Lambert shading.** The ground's material takes the light of the hemisphere light, which mixes a sky
  and a ground colour, and of the directional light, by the cosine between the normal and the light.
- **The render loop.** `requestAnimationFrame` calls `animate()` before each repaint; the animations move
  by the seconds a `Clock` measures, Pickle Rick by a fixed angle per frame.
- **Orbit controls.** The camera moves on a sphere around a target, with its polar angle limited to 90°.

The full explanation is in [Scenes in three.js](../notes/three-js-scenes.md), with the worked numbers of
this scene.

## Tests

```sh
./run computer-graphics/threejs-scene test
```

Seven checks, each compared with a file in
[../tests/expected/threejs-scene](../tests/expected/threejs-scene/):

| Check | What it demonstrates |
|---|---|
| `format` | the page, the stylesheet and the scripts follow prettier |
| `lint` | `script.js` and the test scripts pass the rules of [eslint.config.js](../eslint.config.js) |
| `validate` | the page follows html-validate:standard and the stylesheet is valid CSS |
| `references` | the title of the page, the files it loads and the modules `script.js` imports |
| `served` | the page and its local files load from the web service; the texture and the five models answer 404 |
| `scene` | the trace of the scene: what `init()` builds, each model loaded with a stand-in, the keys, the GUI, a frame and a resize |
| `scene-early-roll` | ticking RollX when only Mew has loaded keeps the frames coming, and Pickle Rick turns once it loads |

A failure prints the difference with the expected file. The trace runs `script.js` under Node.js with
three.js replaced by recorders ([tests/trace.mjs](../tests/trace.mjs)), so it shows what the scene asks of
three.js, not what a browser draws. The [shared tests](../README.md#shared-tests) explain each script.

## Limitations

- The texture of the ground and the five models are not in the repository, so the ground draws black and
  the models and the GUI never appear. [#93](https://github.com/ruanpato/computer-science-studies/issues/93)
  brings a scene with models that can be published.
- The first view shows only the ground: the camera looks $59^\circ$ down with a vertical angle of view of
  $45^\circ$.
- The page loads three.js three times: `http://threejs.org/build/three.min.js`, which answers 404, release
  r105 from cdnjs, which nothing uses, and release r110 as modules, which the scene uses. It also loads
  tween.js and stats.js from `http://threejs.org/examples/js/libs/`, which answer 404 and are not used.
- `clampWhenFinished` and `LoopOnce` are set only on the last animation of Mew. An animation named
  `metarig|SunAction` does not appear in the GUI, and its place in the list of options stays empty.
- Pickle Rick turns a fixed angle per frame, so faster on a display that refreshes faster.
- The script imports `Stats`, creates a `Raycaster` and declares an object `rotation` that nothing uses.
- The keys are read through `event.keyCode`, which browsers keep but mark as deprecated.

## Credits

- The GUI that plays the animations follows the example `webgl_animation_skinning_morph` of three.js r110,
  and the textured ground and the limit of the orbit follow the example `webgl_animation_cloth`; both
  examples are by the three.js authors, under the
  [MIT License](https://github.com/mrdoob/three.js/blob/r110/LICENSE).

## References

- Documentation and examples of three.js r110; SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer
  graphics. 3. ed. A K Peters, 2009; ANGEL, E.; SHREINER, D. Interactive computer graphics. 6. ed.
  Addison-Wesley, 2012. See [computer graphics references](../../docs/references/computer-graphics.md).
