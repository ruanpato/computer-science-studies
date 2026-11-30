**English** · [Português](README.pt-BR.md)

# three.js basics

Two study pages of three.js: the first draws a cube that turns a little every frame and then builds a
group of two meshes, and the second holds the part on groups alone. They show the smallest program that
draws with three.js (a scene, a camera, a renderer, a mesh and a loop) and how objects are grouped in a
scene graph.

| | |
|---|---|
| Area | [Computer graphics](../README.md) |
| Language and tools | JavaScript (classic scripts) and three.js from a CDN; prettier, eslint and html-validate |
| Runs in | `node`, with the `web` service |

## What it asks

The two pages go through the first steps with three.js:

- set up a scene, a perspective camera and a WebGL renderer the size of the window;
- draw a cube with a material that colours each face by its normal, and turn it in a render loop;
- put meshes in a group, hide one and take it out, and read the children and the parent of the group.

## Contents

| File | What it shows |
|---|---|
| [learning-0.html](learning-0.html) | "Basic Three.js using cdn": loads three.js and [learning-0.js](learning-0.js) |
| [learning-0.js](learning-0.js) | a $1 \times 1 \times 1$ cube with `MeshNormalMaterial`, seen from $z = 5$ by a camera with a 75° angle of view, which turns 0.1 radian about x and about y every frame; then a group that gets two meshes with the cube's geometry and material, hides the second and removes it |
| [learning-1.html](learning-1.html) | "Basic object usage Three.js using cdn": loads three.js and [learning-1.js](learning-1.js) |
| [learning-1.js](learning-1.js) | the part on groups alone, which uses a `scene`, a `mesh1` and a `mesh2` it does not declare |
| [style.css](style.css) | a stylesheet with no margins and no scroll bars, which neither page links |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-graphics/threejs-basics test     # start the web service and check both pages
./run computer-graphics/threejs-basics run      # check that they load and print their addresses
./run --stop-services                           # stop the service when done
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

The pages are classic scripts and open from the file, or over HTTP as in
[the scene](../threejs-scene/README.md#natively). To run the checks natively, see
[the README of the area](../README.md#natively).

| System | Requirements | Open the pages |
|---|---|---|
| Linux | a browser | open `learning-0.html` from the file manager or the browser |
| macOS | a browser | the same |
| Windows | a browser | the same |

### Example

```text
$ ./run computer-graphics/threejs-basics run
The pages of threejs-basics are served; open them in a browser:
  http://127.0.0.1:8080/computer-graphics/threejs-basics/learning-0.html
  http://127.0.0.1:8080/computer-graphics/threejs-basics/learning-1.html
./run --stop-services stops the web service.
```

At those addresses both pages are blank, and the console of the browser says
`Uncaught ReferenceError: THREE is not defined`: the address the pages load three.js from answers 404.
The trace of the tests shows what `learning-0.js` asks of three.js when three.js is there:

```text
Mesh#1 = new THREE.Mesh(BoxGeometry#1, MeshNormalMaterial#1)
Scene#1.add(Mesh#1)
PerspectiveCamera#1.position.z = 5
requestAnimationFrame(<function render>)
Mesh#1.rotation.x = 0.1
Mesh#1.rotation.y = 0.1
WebGLRenderer#1.render(Scene#1, PerspectiveCamera#1)
```

## Concepts

- **The smallest three.js program.** A `Scene`, a `PerspectiveCamera(75, aspect, 0.1, 1000)`, a
  `WebGLRenderer` whose canvas goes into the page, and a `Mesh` made of a geometry and a material.
- **The render loop.** `render()` asks for the next frame with `requestAnimationFrame`, turns the cube and
  draws; the speed is per frame, so it depends on the display.
- **Groups.** A `Group` is an `Object3D` with no shape: what it holds moves with it. After the last lines,
  `group.children` holds only `mesh1` and `group.parent` is the scene.

The full explanation is in [Scenes in three.js](../notes/three-js-scenes.md).

## Tests

```sh
./run computer-graphics/threejs-basics test
```

Seven checks, each compared with a file in
[../tests/expected/threejs-basics](../tests/expected/threejs-basics/):

| Check | What it demonstrates |
|---|---|
| `format` | the pages, the stylesheet and the scripts follow prettier |
| `lint` | the scripts pass the rules of [eslint.config.js](../eslint.config.js), except the three names `learning-1.js` uses without declaring them |
| `validate` | both pages follow html-validate:standard and the stylesheet is valid CSS |
| `references` | the title of each page and the files it loads |
| `served` | both pages and their scripts load from the web service |
| `learning-0` | the trace of the first page: the cube, the group and two more frames in which the cube turns |
| `learning-1` | the trace of the second page: it stops at `scene`, which it does not declare |

A failure prints the difference with the expected file. The [shared tests](../README.md#shared-tests)
explain each script.

## Limitations

- Both pages load three.js from `http://threejs.org/build/three.min.js`, which answers 404, so in a browser
  they draw nothing. [#93](https://github.com/ruanpato/computer-science-studies/issues/93) brings a scene
  that runs.
- `learning-1.js` uses `scene`, `mesh1` and `mesh2` without declaring them; it is a passage on groups, not a
  program, and stops at its second line.
- In `learning-0.js`, `mesh1` has the size and place of the cube, so the two overlap.
- The pages also load tween.js and stats.js, which they do not use and which answer 404, and neither links
  [style.css](style.css).
- The cube turns a fixed angle per frame, so faster on a display that refreshes faster.

## References

- Documentation of three.js r110; GORTLER, S. J. Foundations of 3D computer graphics. MIT Press, 2012.
  See [computer graphics references](../../docs/references/computer-graphics.md).
