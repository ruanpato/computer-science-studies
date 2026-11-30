**English** · [Português](three-js-scenes.pt-BR.md)

# Scenes in three.js

A real-time 3D picture is built from a few pieces that every engine has in some form: a tree of objects
placed by transformations, a camera that projects them onto the screen, lights that give their surfaces a
colour, and a loop that draws a new frame many times a second. three.js names these pieces `Scene`,
`PerspectiveCamera`, the lights and `WebGLRenderer`, and this note follows them through the two works of
the area.

**Before reading:** vectors, the dot product and matrix multiplication; angles in radians.
**In this repository:** [threejs-scene](../threejs-scene/README.md), a scene with five models, a GUI and
keys that move the camera, and [threejs-basics](../threejs-basics/README.md), a spinning cube and a group of
meshes.

## The scene graph

Every object of a three.js scene is an `Object3D`: it has a `position`, a `rotation` (kept as a quaternion
as well) and a `scale`, a list of `children` and one `parent`. `scene.add(object)` makes the object a child
of the scene; `group.add(mesh)` makes the mesh a child of the group. The objects form a tree whose root is
the `Scene`, and that tree is the scene graph.

### How it works

Each object turns its three properties into one local matrix, and `Object3D.updateMatrix` composes it as
translation times rotation times scale:

$$
M_\text{local} = T(\mathbf{p})\,R(\mathbf{q})\,S(\mathbf{s})
$$

The matrix that places the object in the world multiplies the matrices of its ancestors, from the root
down:

$$
M_\text{world} = M_\text{world}^\text{parent}\,M_\text{local}
$$

So moving a group moves everything in it, and an object's own `position` is measured in the frame of its
parent. `rotateX(angle)` turns an object about its own x axis, in local space: it multiplies the current
rotation on the right, so successive calls add up.

### Worked example

The ground of the scene is a `PlaneBufferGeometry`, which lies in the xy plane with its normal along $+z$.
The scene sets `mesh.rotation.x = -Math.PI / 2`. A rotation of $\theta$ about x is

$$
R_x(\theta) =
\begin{pmatrix} 1 & 0 & 0 \\ 0 & \cos\theta & -\sin\theta \\ 0 & \sin\theta & \cos\theta \end{pmatrix},
\qquad
R_x\!\left(-\tfrac{\pi}{2}\right) \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}
= \begin{pmatrix} 1 & 0 & 0 \\ 0 & 0 & 1 \\ 0 & -1 & 0 \end{pmatrix} \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}
= \begin{pmatrix} 0 \\ 1 \\ 0 \end{pmatrix}
$$

and the normal now points up, $+y$: the plane has become a floor.

The first study page builds a small graph of its own: a group added to the scene, then two meshes added to
the group, then the second mesh hidden and removed. After those lines `group.children` holds only `mesh1`
and `group.parent` is the scene, as the comments at the end of `learning-0.js` say.

The scene of [threejs-scene](../threejs-scene/README.md) is a flat tree:

```mermaid
flowchart TD
    S[Scene: sky colour 0x87ceeb] --> H[HemisphereLight]
    S --> D[DirectionalLight]
    S --> G[ground: Mesh, 20000 x 20000, rotated -pi/2 about x]
    S --> B[bikini: the scenery, scale 60]
    S --> SB[SpongeBob, scale 80]
    S --> P[Pickle Rick, scale 10]
    S --> F[Fat Psyduck, scale 90]
    S --> M[Mew, scale 0.4]
```

### Cost

Updating the world matrices visits every object once, $\Theta(n)$ for $n$ objects, and each update is a
product of two $4 \times 4$ matrices, a constant amount of work.

### In the code

`init()` in [threejs-scene/script.js](../threejs-scene/script.js) adds the lights and the ground to the
scene, and each `loader.load(...)` callback places a model with `position.set`, `scale.set` and
`rotateY(Math.PI / 2)` before `scene.add(model.scene)`. The group is at the end of
[threejs-basics/learning-0.js](../threejs-basics/learning-0.js).

## The camera and perspective projection

A `PerspectiveCamera(fov, aspect, near, far)` sees a pyramid cut by two planes, the frustum: `fov` is the
vertical angle of view in degrees, `aspect` the width of the picture over its height, and `near` and
`far` the distances of the two planes. Everything inside is drawn; the rest is cut.

### How it works

`updateProjectionMatrix` builds the matrix that maps the frustum onto the cube $[-1, 1]^3$. With
$f = 1/\tan(\text{fov}/2)$, aspect $a$, near $n$ and far $F$, it is

$$
P = \begin{pmatrix}
f/a & 0 & 0 & 0 \\
0 & f & 0 & 0 \\
0 & 0 & \dfrac{F + n}{n - F} & \dfrac{2Fn}{n - F} \\
0 & 0 & -1 & 0
\end{pmatrix}
$$

and a point is divided by its last coordinate, $-z$, after the product: that division is what makes far
things small. The camera reads `fov` and `aspect` only when this matrix is rebuilt, so a change of the
window has to set `camera.aspect` and call `camera.updateProjectionMatrix()`, as `onWindowResize` does.

At a distance $d$ from the camera, the picture shows a slice of the world of height

$$
h = 2\,d\,\tan(\text{fov}/2)
$$

### Worked example

The scene uses `fov = 45`, near 1 and far 50000, and the test window is 1280 by 720 pixels:

| Quantity | Value |
|---|---|
| $a = 1280/720$ | 1.7778 |
| $\tan(22.5^\circ)$ | 0.41421 |
| $f$ | 2.41421 |
| $f/a$ | 1.35800 |

The camera stands at $(500, 297, 10)$ and looks at $(440, 197, 10)$, a point 116.62 units away; the slice it
shows there is $2 \times 116.62 \times 0.41421 = 96.61$ units high. It looks down at
$\arctan(100/60) = 59.04^\circ$ below the horizon, and with half the angle of view, $22.5^\circ$, even the
top edge of the picture points $36.54^\circ$ below the horizon. The first picture is all ground; the sky
shows only after the camera is turned up.

When the window becomes 800 by 600, `onWindowResize` sets the aspect to $1.3333$ and rebuilds $P$; the
trace of the scene test shows both steps.

### In the code

`init()` creates the camera and `camera.lookAt(new THREE.Vector3(440, 197, 10))`; `onWindowResize()`
updates it.

## Lights and Lambert shading

A surface looks bright where light falls on it straight and dark where it falls at a grazing angle. The
Lambert model writes this as the cosine of the angle between the normal $\mathbf{n}$ and the direction
$\mathbf{l}$ towards the light, never below zero:

$$
L_\text{diffuse} = k_d \, c_\text{light} \, \max(0,\ \mathbf{n} \cdot \mathbf{l})
$$

where $k_d$ is the colour of the surface (its texture, here) and $c_\text{light}$ the colour of the light.
`MeshLambertMaterial` computes this at each vertex and interpolates it across each face.

The scene has two lights:

- a `DirectionalLight`, whose direction goes from its position to its target, the origin by default; all
  its rays are parallel, as the sun's are;
- a `HemisphereLight`, which has a sky colour and a ground colour. three.js mixes them by how far the normal
  points towards the light's direction, up here: the weight is $w = \tfrac12(\mathbf{n} \cdot \mathbf{u}) +
  \tfrac12$, so a normal pointing up gets the sky colour, one pointing down the ground colour.

### Worked example

The floor's normal is $\mathbf{n} = (0, 1, 0)$. The directional light is at $(0, 20, 10)$, so

$$
\mathbf{l} = \frac{(0, 20, 10)}{\lVert (0, 20, 10) \rVert} = (0,\ 0.8944,\ 0.4472),
\qquad \mathbf{n} \cdot \mathbf{l} = 0.8944
$$

and the floor gets 89 % of the directional light. The hemisphere light is at $(0, 20, 0)$, straight up:
$\mathbf{n} \cdot \mathbf{u} = 1$, $w = 1$, and the floor gets the full sky colour, `0xffffff`.

Both are multiplied by $k_d$, the colour of the grass texture. The texture is not in the repository, so
it never arrives; in a browser the floor draws black, and the sky, `scene.background = 0x87ceeb`, draws as
the colour $(135, 206, 235)$ where no object covers it.

## The render loop

A browser calls `requestAnimationFrame(callback)` once, before its next repaint, usually as many times a
second as the display refreshes. A loop asks for the next frame at each frame:

```text
animate():
    update what moves
    controls.update()
    requestAnimationFrame(animate)
    renderer.render(scene, camera)
```

`Clock.getDelta()` gives the seconds since its last call, so a speed in units per second, times that
delta, moves things at the same pace on any display.

### Worked example

The study cube turns `0.1` radians per frame about x and about y. At 60 frames a second it turns
$0.1 \times 60 = 6$ radians a second, a full turn in $2\pi/6 \approx 1.05$ seconds; on a 120 Hz display,
twice as fast. Pickle Rick turns the same way, `rotateX(0.1)` per frame. The animations of Mew use the
delta instead: `mixer.update(deltaSeconds)` moves each animation by the time that passed.

## Animations and orbit controls

A glTF model can carry animation clips. An `AnimationMixer` plays them on one model:
`mixer.clipAction(clip)` gives an action, `play()` and `stop()` start and stop it, and `mixer.update(dt)`
advances every action that plays. An action repeats forever unless its `loop` is `THREE.LoopOnce`; with
`clampWhenFinished` it then stays on its last frame.

`OrbitControls` move the camera on a sphere around a `target`. In spherical coordinates, with radius $r$,
polar angle $\varphi$ measured from $+y$ and azimuth $\theta$, the camera stands at

$$
\mathbf{c} = \mathbf{t} + r\,(\sin\varphi \sin\theta,\ \cos\varphi,\ \sin\varphi \cos\theta)
$$

The scene starts with the camera $(60, 100, 0)$ away from the target: $r = 116.62$,
$\varphi = \arccos(100/116.62) = 30.96^\circ$ and $\theta = 90^\circ$. `maxPolarAngle = Math.PI * 0.5`
stops $\varphi$ at $90^\circ$, so the camera never goes below the target's height, and the keys W, A, S, D,
Shift and Ctrl move the target itself by 2 units along z, x and y.

## Common mistakes

- **Changing the camera without rebuilding its matrix.** `camera.aspect = ...` does nothing on screen until
  `camera.updateProjectionMatrix()`.
- **Speeds per frame.** `rotation.x += 0.1` runs faster on a faster display; multiply by the delta of a
  `Clock` to get a speed per second.
- **Using a model before it loads.** `loader.load` returns at once and calls back later. The scene's GUI
  arrives with Mew, so a roll box can be ticked before Pickle Rick has loaded; `animate()` checks that the
  model is there before it turns it, or the frame would stop at an error and no frame would follow.
- **A camera that sees only the ground.** With the angle of the worked example, the first view of the scene
  holds no sky at all.
- **Loading three.js twice.** `index.html` loads three.js r105 as a classic script and `script.js` imports
  r110 as a module; only the module is used.

## Check yourself

1. Why does the floor need `rotation.x = -Math.PI / 2`, and what would $+\pi/2$ do to its normal?
2. With `fov = 45`, how high is the slice of the world seen at 500 units? (Answer: about 414 units.)
3. Change `0.1` in [threejs-basics/learning-0.js](../threejs-basics/learning-0.js) to a speed per second
   with a `THREE.Clock`, and check with `./run computer-graphics/threejs-basics test` which lines of the
   trace change.
4. At which polar angle does `maxPolarAngle` stop the orbit, and what would the camera see past it?

## References

- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. A K Peters, 2009. For
  transformations, viewing and shading.
- ANGEL, E.; SHREINER, D. Interactive computer graphics. 6. ed. Addison-Wesley, 2012. For the pipeline, the
  camera and lighting in an OpenGL program.
- HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014. For scene
  graphs and the camera.
- GORTLER, S. J. Foundations of 3D computer graphics. MIT Press, 2012. For frames, rotations and
  projection, with the matrices worked out.
- DUNN, F.; PARBERRY, I. 3D math primer for graphics and game development. 2. ed. A K Peters, 2011. For
  vectors, matrices, rotations and spherical coordinates.
- three.js documentation, release r110, for each class named above.

All are listed, with their ISBNs, in the [computer graphics references](../../docs/references/computer-graphics.md).
