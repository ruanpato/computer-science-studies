**English** · [Português](three-js-scenes.pt-BR.md)

# Scenes in three.js

A real-time 3D picture is built from a few pieces that every engine has in some form: a tree of objects
placed by transformations, a camera that projects them onto the screen, lights that give their surfaces a
colour, and a loop that draws a new frame many times a second. three.js names these pieces `Scene`,
`PerspectiveCamera`, the lights and `WebGLRenderer`, and this note follows them through the two works of
the area that use it. What happens to a triangle after that is in [The graphics pipeline](graphics-pipeline.md).

**Before reading:** vectors, the dot product and matrix multiplication; angles in radians.
**In this repository:** [threejs-scene](../threejs-scene/README.md), a bus stop in the desert made of spheres,
cylinders and boxes, with a panel and keys that move the camera, and [threejs-basics](../threejs-basics/README.md), a spinning cube and a group of
meshes.

## The scene graph

Every object of a three.js scene is an `Object3D`: it has a `position`, a `rotation` (kept as a quaternion
as well) and a `scale`, a list of `children` and one `parent`. `scene.add(object)` makes the object a child
of the scene; `group.add(mesh)` makes the mesh a child of the group. The objects form a tree whose root is
the `Scene`, and that tree is the scene graph.

### How it works

Each object turns its three properties into one local matrix, and `Object3D.updateMatrix` composes it as
translation times rotation times scale:

```math
M_\text{local} = T(\mathbf{p})\,R(\mathbf{q})\,S(\mathbf{s})
```

The matrix that places the object in the world multiplies the matrices of its ancestors, from the root
down:

```math
M_\text{world} = M_\text{world}^\text{parent}\,M_\text{local}
```

So moving a group moves everything in it, and an object's own `position` is measured in the frame of its
parent. `rotateX(angle)` turns an object about its own x axis, in local space: it multiplies the current
rotation on the right, so successive calls add up.

### Worked example

The ground of the scene is a `PlaneGeometry`, which lies in the xy plane with its normal along $+z$.
The scene sets `ground.rotation.x = -Math.PI / 2`. A rotation of $\theta$ about x is

```math
R_x(\theta) =
\begin{pmatrix} 1 & 0 & 0 \\ 0 & \cos\theta & -\sin\theta \\ 0 & \sin\theta & \cos\theta \end{pmatrix},
\qquad
R_x\!\left(-\tfrac{\pi}{2}\right) \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}
= \begin{pmatrix} 1 & 0 & 0 \\ 0 & 0 & 1 \\ 0 & -1 & 0 \end{pmatrix} \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}
= \begin{pmatrix} 0 \\ 1 \\ 0 \end{pmatrix}
```

and the normal now points up, $+y$: the plane has become a floor.

The first study page builds a small graph of its own: a group added to the scene, then two meshes added to
the group, then the second mesh hidden and removed. After those lines `group.children` holds only `mesh1`
and `group.parent` is the scene, as the comments at the end of `learning-0.js` say.

The scene of [threejs-scene](../threejs-scene/README.md) is a deeper tree. A part of it:

```mermaid
flowchart TD
    S[Scene] --> H[HemisphereLight]
    S --> D[DirectionalLight]
    S --> G["ground: Mesh, turned -pi/2 about x"]
    S --> B[barrel]
    S --> C["cactus: at (-1.7, 0, 1.1), turned 18 degrees about y"]
    C --> K[cactus body]
    K --> T[trunk, eyes, mouth, flower]
    K --> L[left arm]
    K --> R["right arm: at (0.3, 1.2, 0)"]
    R --> F[four meshes]
```

The arm waves when its group turns, and its four meshes go with it. The cactus hops when its body moves, and the arms go
too. Where is the shoulder of the right arm in the world? Its position, $(0.3,\ 1.2,\ 0)$, is turned by the $18^\circ$ of
the cactus and then moved to where the cactus is:

```math
\begin{pmatrix} -1.7 \\ 0 \\ 1.1 \end{pmatrix} +
\begin{pmatrix} 0.3\cos 18^\circ \\ 1.2 \\ -0.3\sin 18^\circ \end{pmatrix}
= \begin{pmatrix} -1.415 \\ 1.2 \\ 1.007 \end{pmatrix}
```

### Cost

Updating the world matrices visits every object once, $\Theta(n)$ for $n$ objects, and each update is a
product of two $4 \times 4$ matrices, a constant amount of work.

### In the code

The objects are data, in [threejs-scene/objects.js](../threejs-scene/objects.js): a part has a shape or parts of its own,
and `createObject` in [build-objects.js](../threejs-scene/build-objects.js) makes a `Mesh` or a `Group` of each one.
`init()` in [script.js](../threejs-scene/script.js) adds them to the scene, with the lights and the ground. A smaller
group is at the end of
[threejs-basics/learning-0.js](../threejs-basics/learning-0.js).

## Shapes and textures

A graphics card draws triangles, so every shape is made of them. A `BoxGeometry` has 12. A `CylinderGeometry` with $n$
faces around has $2n$ triangles on the side and $n$ on each end. More faces make a rounder shape and take longer to draw.
The normals do part of the work: each vertex of a sphere has the normal of the sphere, and not the one of its triangle, so
the light changes smoothly across the faces. `flatShading` uses the normal of the triangle, and the faces appear.

A **texture** is a picture put on a surface. Each vertex has coordinates $(u, v)$ in it, from 0 to 1, and a pixel between
the vertices gets the colour between them. With `RepeatWrapping` and `repeat.set(80, 80)`, the same 128 by 128 pixels cover
the ground 80 times in each direction. The left edge has to continue the right one, or each copy shows a seam.

### Worked example

The sand is computed, in [sand.js](../threejs-scene/sand.js). With $x$ and $y$ in pixels and

$$
u = \frac{2\pi x}{128}, \qquad v = \frac{2\pi y}{128},
$$

the ripples are $\sin(6v + 0.9\sin u + 0.5\sin 2u)$. The term $6v$ makes six ripples from the bottom to the top, and the
other two bend them. Every angle is a whole number of turns at the edge of the picture, so the value at $x = 128$ is the one at
$x = 0$, and there is no seam.

Far away, many pixels of the texture fall on one pixel of the screen. Reading only one of them makes the sand flicker as the
camera moves. The card keeps smaller copies of the texture, each with half the width of the one before, and reads the copy of the
right size. These are the **mipmaps**, and they take a third more memory:

$$
1 + \frac14 + \frac1{16} + \cdots = \frac43
$$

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

```math
h = 2\,d\,\tan(\text{fov}/2)
```

### Worked example

The scene uses `fov = 45`, near 0.1 and far 200. In a window of 1280 by 720 pixels:

| Quantity | Value |
|---|---|
| $a = 1280/720$ | 1.7778 |
| $\tan(22.5^\circ)$ | 0.41421 |
| $f$ | 2.41421 |
| $f/a$ | 1.35800 |

The camera stands at $(7.3, 4, 10.5)$ and looks at $(0.9, 1.1, 0)$, a point 12.63 metres away; the slice it shows there
is $2 \times 12.63 \times 0.41421 = 10.47$ metres high. It looks down at
$\arcsin(2.9/12.63) = 13.27^\circ$ below the horizon. Half the angle of view is $22.5^\circ$, so the top edge of the
picture points $9.23^\circ$ above the horizon, and there is sky in the first view.

When the window becomes 800 by 600, `onWindowResize` sets the aspect to $1.3333$ and rebuilds $P$, and a ball stays
round.

### In the code

`init()` creates the camera, `resetView()` puts it in its first place, and `onWindowResize()` updates it. A test changes the
size of the window and compares the aspect.

## Lights and Lambert shading

A surface looks bright where light falls on it straight and dark where it falls at a grazing angle. The
Lambert model writes this as the cosine of the angle between the normal $\mathbf{n}$ and the direction
$\mathbf{l}$ towards the light, never below zero:

```math
L_\text{diffuse} = k_d \, c_\text{light} \, \max(0,\ \mathbf{n} \cdot \mathbf{l})
```

where $c_\text{light}$ is the colour of the light times its strength, and $k_d$ says how much of each colour the surface
gives back: its colour $c$ divided by $\pi$, because the light that arrives leaves in every direction of a half sphere.
`MeshLambertMaterial` computes this at each pixel, with the normal interpolated across the face.

The scene has two lights:

- a `DirectionalLight`, the sun, whose direction goes from its position to its target, the origin by default; all
  its rays are parallel;
- a `HemisphereLight`, which has a sky colour and a ground colour. three.js mixes them by how far the normal
  points towards the light's direction, up here: the weight is $`w = \tfrac12(\mathbf{n} \cdot \mathbf{u}) +
  \tfrac12`$, so a normal pointing up gets the sky colour, one pointing down the ground colour.

### Worked example

A grey plate, `0x808080`, lies on the ground, so its normal is $\mathbf{n} = (0, 1, 0)$. At 10 in the morning the sun of the
scene is at $(10,\ 17.32,\ 9)$:

$$
\mathbf{l} = \frac{(10,\ 17.32,\ 9)}{\lVert (10,\ 17.32,\ 9) \rVert} = (0.456,\ 0.790,\ 0.410),
\qquad \mathbf{n} \cdot \mathbf{l} = 0.790
$$

The hemisphere light comes from straight up: $\mathbf{n} \cdot \mathbf{u} = 1$, $w = 1$, and the plate gets the full colour of the
sky, white. The sun has a strength of 2.6 and the sky of 1.6, so the light that arrives in red, where the sun has the value 1, is

$$
2.6 \times 1 \times 0.790 + 1.6 = 3.653
$$

A colour such as `0x80`, 128 of 255, is written in sRGB, where equal steps look equal, and light has to be added in values that are
proportional to it. There `0x80` is 0.216, and not 0.5:

| Channel | Sun colour | in light | Light that arrives | $\times\ 0.216/\pi$ | back to sRGB |
|---|---|---|---|---|---|
| red | 255 | 1 | 3.653 | 0.251 | 137 |
| green | 244 | 0.905 | 3.458 | 0.238 | 134 |
| blue | 221 | 0.723 | 3.085 | 0.212 | 127 |

A test puts that plate in the scene and reads its pixel, which has to be within 3 of $(137, 134, 127)$ in each channel.

### Shadows

The formula knows the plate and the light, and not what is between them. For shadows, the scene is drawn once more, from where the sun
is, and only the distances are kept. A point is in the shadow when the sun sees something nearer in its direction. The picture
of the distances has 2048 by 2048 pixels for 18 by 18 metres, so a pixel of it is 9 millimetres wide, and the edge of a shadow is as
sharp as that.

## The render loop

A browser calls the function given to `requestAnimationFrame` once, before its next repaint, usually as many times a
second as the display refreshes. A loop asks for the next frame at each frame. `renderer.setAnimationLoop(animate)` does the
asking:

```text
animate(time):
    timer.update(time)
    move what moves, by its speed times timer.getDelta()
    controls.update()
    renderer.render(scene, camera)
```

`Timer.getDelta()` gives the seconds between the last two frames, so a speed in units per second, times that delta, moves
things at the same pace on any display. (Older programs use `Clock`, which release 183 of three.js deprecated.)

### Worked example

The study cube turns `0.1` radians per frame about x and about y. At 60 frames a second it turns
$0.1 \times 60 = 6$ radians a second, a full turn in $2\pi/6 \approx 1.05$ seconds; on a 120 Hz display,
twice as fast. The barrel of the scene turns 3 radians per second. At 60 frames a second that is $3/60 = 0.05$ per frame, and at 5
frames a second, on a computer without a graphics card, $3/5 = 0.6$: in both cases a turn takes $2\pi/3 \approx 2.09$ seconds.

## Animations and orbit controls

An animation is a list of **keyframes**: at this second, this part has this position or this rotation. Between two of them the
value is interpolated, a position along a line, and a rotation, kept as a quaternion, along the shortest arc at a constant
speed. An `AnimationClip` holds the tracks, one for each part that moves. An `AnimationMixer` plays clips on one model:
`mixer.clipAction(clip)` gives an action, `play()` and `stop()` start and stop it, and `mixer.update(dt)` advances every
action that plays. An action repeats forever unless its `loop` is `THREE.LoopOnce`.

The cactus waves with one track, for its right arm. The arm turns about z to $-45^\circ$ at 0.4 seconds and to $-15^\circ$ at 0.7
seconds. At 0.55 seconds, half of the way, it is at $-30^\circ$. The last keyframe, at 2 seconds, is the first one again, so the
repetition has no jump.

`OrbitControls` move the camera on a sphere around a `target`. In spherical coordinates, with radius $r$,
polar angle $\varphi$ measured from $+y$ and azimuth $\theta$, the camera stands at

```math
\mathbf{c} = \mathbf{t} + r\,(\sin\varphi \sin\theta,\ \cos\varphi,\ \sin\varphi \cos\theta)
```

The scene starts with the camera $(6.4, 2.9, 10.5)$ away from the target: $r = 12.63$,
$\varphi = \arccos(2.9/12.63) = 76.73^\circ$ and $\theta = \arctan(6.4/10.5) = 31.36^\circ$. `maxPolarAngle = Math.PI * 0.5`
stops $\varphi$ at $90^\circ$, so the camera never goes below the target's height, and the target stays at least 0.3 metres above
the ground. The keys move the target and the camera by the same vector. W goes where the camera looks, level with the
ground: $(0, 0, -1)$ turned by $\theta$ about y.

## Common mistakes

- **Changing the camera without rebuilding its matrix.** `camera.aspect = ...` does nothing on screen until
  `camera.updateProjectionMatrix()`.
- **Speeds per frame.** `rotation.x += 0.1` runs faster on a faster display; multiply by the delta of a
  `Timer` to get a speed per second.
- **Turning about the wrong point.** A group turns about its own origin. The origin of an arm has to be in the shoulder, and the
  origin of a barrel in its middle.
- **Adding light in sRGB.** A colour texture has to say that it is sRGB (`texture.colorSpace = THREE.SRGBColorSpace`), or the
  picture comes out pale.
- **Two copies of three.js.** A module that loads its own copy has another `Mesh` and another `Vector3`, and tests such as
  `instanceof` fail. The import map of the page gives the same file to every `import "three"`.
- **A version that moves.** An address without a version gives another library one day. `package-lock.json` has the version
  and the checksum.

## Check yourself

1. Why does the floor need `rotation.x = -Math.PI / 2`, and what would $+\pi/2$ do to its normal?
2. With `fov = 45`, how high is the slice of the world seen at 500 units? (Answer: about 414 units.)
3. Change `0.1` in [threejs-basics/learning-0.js](../threejs-basics/learning-0.js) to a speed per second
   with a `THREE.Clock`, and check with `./run computer-graphics/threejs-basics test` which lines of the
   trace change.
4. In the panel of the scene, put the sun at strength 0. Which colour does the grey plate of the worked example have then?
   (Answer: 1.6 of light in the three channels, so $(93, 93, 93)$.)
5. Turn on the wireframe, and count the triangles of a post. Which number in `build-objects.js` is behind them?
6. At which polar angle does `maxPolarAngle` stop the orbit, and what would the camera see past it?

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
- three.js documentation, for each class named above: of release r187 for the scene, and of r110 for the study pages.

All are listed, with their ISBNs, in the [computer graphics references](../../docs/references/computer-graphics.md).
