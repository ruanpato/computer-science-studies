**English** · [Português](README.pt-BR.md)

# Computer graphics

Real-time 3D in the browser with three.js, from 2019: a scene with five glTF models, lights, a GUI and keys
that move the camera, and two study pages, a spinning cube and a group of meshes. Each folder below is a
work of its own, with its README, its tests and a command that serves it.

| Work | What it shows | Runs in |
|---|---|---|
| [threejs-scene](threejs-scene/README.md) | a sky, a ground and five models (a scenery, SpongeBob, Pickle Rick, Fat Psyduck and Mew), with a GUI that plays Mew's animations and rolls Pickle Rick, and keys that move the point the camera orbits | `node`, with the `web` service |
| [threejs-basics](threejs-basics/README.md) | a cube that turns a little every frame, and a group that gets two meshes, hides one and removes it | `node`, with the `web` service |

The scene needs a texture and five models that are not in the repository, so in a browser it shows only
the sky and a black ground; [#93](https://github.com/ruanpato/computer-science-studies/issues/93) brings a
scene that runs with models that can be published. The study pages load three.js from an address that no
longer answers, so they draw nothing. The tests check both works without a browser.

From the root of the repository:

```sh
./run computer-graphics/threejs-scene test    # start the web service and check the scene
./run computer-graphics/threejs-scene run     # check that its page loads and print its address
./run --stop-services                         # stop the service when done
```

While the `web` service runs, the pages are at <http://127.0.0.1:8080/computer-graphics/>. It serves the
whole repository read-only, and only on this machine. On Windows PowerShell, use `.\run.ps1` with the same
arguments.

The full explanation is in [Scenes in three.js](notes/three-js-scenes.md): the scene graph and its
matrices, the perspective camera, Lambert shading with the two lights of the scene, the render loop,
animations and orbit controls. The books and the documentation it cites are in the
[computer graphics references](../docs/references/computer-graphics.md).

## Shared tests

The works share the scripts in [tests](tests/); the `work.toml` of each work calls
[tests/run-tests.sh](tests/run-tests.sh) with its folder, and [tests/open.sh](tests/open.sh) to open it.

| Script | What it does |
|---|---|
| [tests/run-tests.sh](tests/run-tests.sh) | runs every check of one work and compares what each prints with `tests/expected/<work>/`; `--record` writes those files |
| [tests/trace.mjs](tests/trace.mjs) | runs a script under Node.js with three.js, dat.gui and the page replaced by recorders, and prints every object it creates, property it sets and method it calls |
| [tests/served.mjs](tests/served.mjs) | loads each page of a work from the web service, with the local files it references and the files its script asks three.js to load; files on other sites are listed and not requested |
| [tests/open.sh](tests/open.sh) | checks that the pages of one work load and prints their addresses |

`run-tests.sh` also checks the format with prettier, the scripts with the rules of
[eslint.config.js](eslint.config.js) and the pages with html-validate, in the standard rules of
[.htmlvalidate.json](.htmlvalidate.json). A trace shows what a script asks of three.js, not what a browser
draws, and its stand-ins answer every question, so a trace says nothing about the version of three.js.

### Natively

The scene is an ES module, which browsers do not load from a file: serve the repository over HTTP. From
its root:

| System | Requirements | Serve the pages |
|---|---|---|
| Linux | Python 3 | `python3 -m http.server 8000` |
| macOS | Python 3 (`brew install python`) | `python3 -m http.server 8000` |
| Windows | Python 3 from [python.org](https://www.python.org/downloads/), with the `py` launcher | `py -m http.server 8000` |

Then open <http://127.0.0.1:8000/computer-graphics/threejs-scene/index.html>; the browser needs internet
access to load three.js. With Node.js installed, in this folder, `node tests/served.mjs threejs-scene
http://127.0.0.1:8000` checks the pages against that server, and
`node tests/trace.mjs scene threejs-scene/script.js` prints the trace of the scene. The format and lint
checks need the tools of the [node image](../containers/node/web-tools/package.json): in this folder,
`npm ci --prefix ../containers/node/web-tools`, then, with `../containers/node/web-tools/node_modules/.bin`
on the `PATH`, `prettier --check threejs-scene` and `eslint threejs-scene/script.js`. These commands were
checked inside the container images, and not on macOS or Windows.
