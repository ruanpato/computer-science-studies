**English** · [Português](graphics-pipeline.pt-BR.md)

# The graphics pipeline

A graphics card draws triangles, and it draws all of them in the same way: the corners go through a chain of matrices, the triangle becomes a set
of pixels, each pixel keeps the nearest triangle, and the pixel gets a colour from the light at that point. This note follows one triangle through that
chain, with numbers small enough for paper.

**Before reading:** vectors, the dot and the cross product, and matrix multiplication. [Scenes in three.js](three-js-scenes.md) shows the same
pieces from the outside.
**In this repository:** [software-rasteriser](../software-rasteriser/README.md) does each step below in C, without a graphics library. [Ray tracing](ray-tracing.md)
is the other way to draw the same triangles.

## One vertex through four frames

A vertex is written in the frame of its own mesh. It has to end at a place of the screen, and it gets there in steps that each have one job:

| Frame | What the origin is | How a point gets there |
|---|---|---|
| object | the middle of the mesh | it is written there |
| world | a place of the scene | the model matrix: stretch, then turn, then move |
| camera | the eye, which looks along $-z$ | the view matrix |
| clip space | the eye, with the view made into a cube | the projection matrix |

The points have a fourth number, $w = 1$. With it, one $4 \times 4$ matrix can also move a point, because the last column is multiplied by 1. A direction has
$w = 0$, and no matrix moves it.

### How it works

A matrix multiplies the column vector on its right, so in a product the last matrix happens first:

```math
\mathbf{p}_\text{clip} = P\,V\,M\,\mathbf{p}, \qquad M = T\,R\,S
```

The view matrix is made of three unit vectors: $\mathbf{b}$ from the target to the eye, $\mathbf{r}$ to the right and $\mathbf{u}$ up. Its rows are these
vectors, and the last column brings the eye $\mathbf{e}$ to the origin:

```math
V = \begin{bmatrix}
r_x & r_y & r_z & -\mathbf{r} \cdot \mathbf{e} \cr
u_x & u_y & u_z & -\mathbf{u} \cdot \mathbf{e} \cr
b_x & b_y & b_z & -\mathbf{b} \cdot \mathbf{e} \cr
0 & 0 & 0 & 1
\end{bmatrix}
```

The perspective makes things smaller in proportion to their distance, and a matrix cannot divide. So the projection puts the distance in $w$, and the
division comes later. With a vertical angle $\theta$, the aspect $a$ (width over height) and the planes at the distances $n$ and $f$:

```math
P = \begin{bmatrix}
c / a & 0 & 0 & 0 \cr
0 & c & 0 & 0 \cr
0 & 0 & \frac{n + f}{n - f} & \frac{2 n f}{n - f} \cr
0 & 0 & -1 & 0
\end{bmatrix}, \qquad c = \frac{1}{\tan(\theta / 2)}
```

After the division by $w$, what the camera sees is inside the cube from $-1$ to $1$, with $-1$ at the near plane and $1$ at the far one.

### Worked example

The camera is at the origin and looks along $-z$, with 90° and a square picture, so $c = 1$ and $a = 1$. The planes are at $n = 1$ and $f = 5$, which gives
$(1 + 5) / (1 - 5) = -1.5$ and $2 \cdot 5 / (1 - 5) = -2.5$ in the third row. The triangle is already in the world:

| | Point $(x, y, z)$ | In clip space $(x, y, -1.5 z - 2.5, -z)$ | Divided by $w$ | On a screen of 8 by 8 |
|---|---|---|---|---|
| A | $(-1, -1, -2)$ | $(-1, -1, 0.5, 2)$ | $(-0.5, -0.5, 0.25)$ | $(2, 6)$ |
| B | $(4, -4, -4)$ | $(4, -4, 3.5, 4)$ | $(1, -1, 0.875)$ | $(8, 8)$ |
| C | $(0, 2, -2)$ | $(0, 2, 0.5, 2)$ | $(0, 1, 0.25)$ | $(4, 0)$ |

The last column is $(x + 1) / 2 \cdot 8$ and $(1 - y) / 2 \cdot 8$: on the screen $y$ goes down.

### A normal is not a direction

A normal says which way a surface faces, and it has to stay perpendicular to the surface. Take a slope that goes along $(1, -1, 0)$, with the normal
$(1, 1, 0)$, and stretch it to twice its width. The slope now goes along $(2, -1, 0)$. The same matrix would take the normal to $(2, 1, 0)$, whose dot product
with the slope is $3$. The right normal is $(1, 2, 0)$, up to its length: $2 - 2 = 0$.

The rule comes from that dot product. If the points go through $M$, the normals go through a matrix $N$ with
$(N \mathbf{n})^T (M \mathbf{t}) = \mathbf{n}^T \mathbf{t}$ for every direction $\mathbf{t}$ of the surface, so $N^T M = I$ and

```math
N = (M^{-1})^T
```

For a rotation the inverse is the transpose and $N = M$, which is why the mistake only shows on what is stretched.

### In the code

`look_at`, `perspective` and `transform_normal` are in [vec.c](../software-rasteriser/src/vec.c), and `transform_vertices` in
[pipeline.c](../software-rasteriser/src/pipeline.c) applies them.

## Clipping

The division by $w$ is right for what is in front of the eye. A point behind it has a negative $w$, and the division turns it around: it would land on the
screen, upside down. A point in the plane of the eye has $w = 0$ and lands nowhere. So what is nearer than the near plane has to go before the division.

### How it works

In clip space the near plane is $z = -w$, and $d = w + z$ is positive on the visible side. The algorithm of Sutherland and Hodgman walks around the
polygon:

```text
for each edge from P to Q:
    if d(P) >= 0: keep P
    if d(P) and d(Q) have different signs:
        t = d(in) / (d(in) - d(out))          in and out: the end inside and the end outside
        keep in + t (out - in)
```

A triangle cut by one plane becomes nothing, a triangle or a quadrilateral, which is cut in two again. The same walk works for the other planes of
the view, one after the other.

### Worked example

The edge goes from $(0, 0, -5)$, 5 metres in front of the eye, to $(0, 0, 3)$, 3 metres behind it, and the near plane is at 1 metre. With $n = 1$ and $f = 5$
as above, $d = w + z_\text{clip} = -z - 1.5 z - 2.5 = -2.5 z - 2.5$. At the ends it is $10$ and $-10$, so $t = 10 / 20 = 0.5$ and the cut is at
$z = -5 + 0.5 \cdot 8 = -1$: on the near plane, as it should.

Two triangles that share the edge may walk along it in opposite directions. If one computed the cut from P to Q and the other from Q to P, the last bits could
differ, and a line of pixels could stay open between them. Starting always at the end that is inside gives both the same numbers.

### In the code

`clip_polygon` and `cross_plane`, in [pipeline.c](../software-rasteriser/src/pipeline.c). Each new corner also keeps how much it has of the three corners of the
triangle of the mesh, and everything else is interpolated from that.

## Which pixels a triangle covers

Walk around a triangle, always with the inside on the same hand. A point is inside when it is on that hand of the three edges.

### How it works

For an edge from $\mathbf{a}$ to $\mathbf{b}$ and a point $\mathbf{p}$, the edge function is the cross product of two vectors of the screen:

```math
E_{ab}(\mathbf{p}) = (b_x - a_x)(p_y - a_y) - (b_y - a_y)(p_x - a_x)
```

Its sign is the side, and its value is twice the area of the triangle $(\mathbf{a}, \mathbf{b}, \mathbf{p})$. The three small triangles around $\mathbf{p}$ fill
the large one, so their areas, divided by the area of the whole, add up to 1. These are the barycentric coordinates: how much $\mathbf{p}$ has of each corner.

From one pixel to the next one on the right, $E_{ab}$ changes by $-(b_y - a_y)$, and to the next row by $b_x - a_x$. The test of a pixel is three additions and three
comparisons, which is the idea of Pineda's paper.

### Worked example

The triangle of the table is A $(2, 6)$, B $(8, 8)$ and C $(4, 0)$ on the screen. Going from A to C to B, the area is positive where $y$ goes down:

```math
E_{AC}(B) = (4 - 2)(8 - 6) - (0 - 6)(8 - 2) = 4 + 36 = 40
```

The pixel in the column 4 and the row 4 has its middle at $\mathbf{p} = (4.5, 4.5)$:

```math
\begin{aligned}
E_{CB}(\mathbf{p}) &= (8 - 4)(4.5 - 0) - (8 - 0)(4.5 - 4) = 14 &&\Rightarrow \lambda_A = 14 / 40 = 0.35 \cr
E_{AC}(\mathbf{p}) &= (4 - 2)(4.5 - 6) - (0 - 6)(4.5 - 2) = 12 &&\Rightarrow \lambda_B = 12 / 40 = 0.30 \cr
E_{BA}(\mathbf{p}) &= (2 - 8)(4.5 - 8) - (6 - 8)(4.5 - 8) = 14 &&\Rightarrow \lambda_C = 14 / 40 = 0.35
\end{aligned}
```

The three are positive, so the pixel is covered, and they add up to 1.

### The pixels on an edge

When $E = 0$ the middle of the pixel is on the edge itself. If both triangles of a shared edge took it, it would be painted twice, which shows when the
colours are mixed; if none did, there would be a hole. The rule that graphics cards use is that a triangle owns its top and its left edges:

- a top edge is horizontal and the triangle is below it;
- a left edge is not horizontal and the triangle is on its right.

The shared edge is the right one, or the bottom one, for the other triangle, so exactly one of them owns the pixel. Another way to see the rule: move every middle
by a tiny bit to the right, and by a much tinier bit down. No middle is on an edge any more, and the answers are the same.

"Exactly" needs whole numbers. The corners are rounded to 1/256 of a pixel, and with a screen of at most $2^{14}$ samples on each side the edge functions fit in 53
bits, without any rounding after that.

### In the code

`edge` and `owns_edge` are in [pipeline.h](../software-rasteriser/src/pipeline.h), and `rasterise_triangle` in
[pipeline.c](../software-rasteriser/src/pipeline.c) walks over the pixels.

## Which triangle is in front

Two early answers come before any pixel. A closed shape never shows the inner side of its triangles, and on the screen those have their corners in the opposite
order: the sign of the area says which ones they are. That is back-face culling, and it drops about half of the triangles of a closed shape.

For the rest, the z-buffer keeps the smallest depth seen so far at each pixel, together with the triangle that had it. The triangles may come in any order, also
when they go through each other.

### Worked example

In the example, the depth after the division is $0.25$ at A and C and $0.875$ at B. A plane stays a plane in clip space and after the division, so $z / w$ is
interpolated with the coordinates of the screen:

```math
0.35 \cdot 0.25 + 0.30 \cdot 0.875 + 0.35 \cdot 0.25 = 0.4375
```

That is not half way between the planes. From $z / w = 1.5 - 2.5 / w$ the distance is $w = 2.5 / (1.5 - 0.4375) = 2.35$ metres. Most of the numbers from $-1$ to $1$ are used
close to the near plane: with the planes at 0.1 and 200 metres, half of them are gone at 0.2 metres. A near plane that is too close leaves few numbers for the
rest of the scene.

### Cost

With $T$ triangles and $F$ fragments (pixels, counted once for each triangle over them) the cost is $O(T + F)$, and the memory is one depth and one number for each
pixel. The bus stop has 26,768 triangles and, at 640 by 400, 284,647 fragments for 204,227 pixels with something in front: 1.4 for each.

The classic order is to compute the colour of each fragment and throw it away when something nearer comes. The rasteriser of this repository keeps only the number of
the triangle and computes the colours at the end, once for each pixel, which also keeps the stages apart.

## The perspective in the middle of a triangle

Look along a wall. The bricks that are far away are narrow on the screen, so half of the wall on the screen is not half of the wall. The barycentric coordinates of the
screen are right for the screen and wrong for the wall.

### How it works

What does change in a straight line on the screen is $1 / w$, and every value divided by $w$. So divide, interpolate, and undo the division:

```math
\mu_i = \frac{\lambda_i / w_i}{\sum_j \lambda_j / w_j}
```

The $\mu_i$ are the barycentric coordinates in the world, for the position, the normal and the place in the texture.

### Worked example

A wall begins 1 metre away, at the left border of the screen, and ends 3 metres away, at the right one. A quarter of the way on the screen,
$\lambda = (0.75, 0.25)$:

```math
\mu_\text{far} = \frac{0.25 / 3}{0.75 / 1 + 0.25 / 3} = \frac{0.0833}{0.8333} = 0.1
```

A tenth of the wall, and not a quarter of it. In the triangle from before, $1 / w$ at the pixel is $0.35 / 2 + 0.30 / 4 + 0.35 / 2 = 0.425$, and

```math
\mu_A = \frac{0.175}{0.425} = \frac{7}{17}, \qquad \mu_B = \frac{0.075}{0.425} = \frac{3}{17}, \qquad \mu_C = \frac{7}{17}
```

The point is at $z = -2 \cdot \frac{14}{17} - 4 \cdot \frac{3}{17} = -2.35$, which is the distance that the z-buffer gave.

### In the code

`fragment_at`, in [pipeline.c](../software-rasteriser/src/pipeline.c). With `--interpolation affine` the program leaves the division undone, and the board of the marbles
bends at the diagonal of its two triangles.

## The light of a point

Phong's model adds three kinds of light that leave a point towards the eye:

- **ambient**: light that comes from everywhere, after it went around the scene;
- **diffuse**: what a matt surface spreads in all directions. The same beam covers more of a surface that is turned away, so it counts by the cosine of the angle
  between the normal and the light;
- **specular**: the highlight of a smooth surface, around the direction in which a mirror would send the light.

### How it works

All the vectors have length 1 and leave the point: $\mathbf{n}$ is the normal, $\mathbf{l}_i$ goes to the light $i$, $\mathbf{v}$ goes to the eye, and
$\mathbf{r}_i = 2 (\mathbf{n} \cdot \mathbf{l}_i) \mathbf{n} - \mathbf{l}_i$ is the mirror direction.

```math
L = k_d \left( L_a + \sum_i L_i \max(0, \mathbf{n} \cdot \mathbf{l}_i) \right) + k_s \sum_i L_i \max(0, \mathbf{r}_i \cdot \mathbf{v})^m
```

$k_d$ is the colour of the surface and $k_s$ the strength of the highlight. The exponent $m$ makes it narrow: with $m = 10$, 30° away from the mirror direction the
highlight has $0.866^{10} = 0.24$ of its strength, and with $m = 90$ almost nothing. A light behind the surface gives nothing at all.

### Worked example

A surface faces up, the light comes from 60° away from the normal with strength $0.8$, the ambient light is $0.3$, and the surface has $k_d = 1$, $k_s = 0.5$ and $m = 10$. With the eye
exactly in the mirror direction:

```math
L = 1 \cdot (0.3 + 0.8 \cdot \cos 60^\circ) + 0.5 \cdot 0.8 \cdot 1^{10} = 0.7 + 0.4 = 1.1
```

That is more than the screen can show, and it becomes white. With the eye straight above, 60° away from the mirror direction, the highlight is $0.5 \cdot 0.8 \cdot 0.5^{10} = 0.0004$, and
the surface has $0.7$.

### One light for the triangle, or for each pixel

Flat shading works the light out once, with the normal of the plane of the triangle, and a sphere looks like a cut stone. Phong's second idea was to interpolate the normals of the
corners and to work the light out at each pixel. The triangles are still there, and the outline shows them, but the light does not.

### Adding light needs linear numbers

The levels of a picture file are not amounts of light. sRGB gives more of its 256 levels to the dark colours, where the eye sees finer steps, and its level 128 is 22% of the light of the
level 255. Light can only be added as amounts, so a colour is made linear when it is read, and goes back to sRGB in the last step. The mean of a white and a black sample is half of the
light, which is the level 188. Whoever averages the levels gets 128, and borders that are too dark.

### In the code

`light_surface` and `surface_light` are in [lighting.c](../software-rasteriser/src/lighting.c), `linear_from_srgb` and `srgb_level` in
[image.c](../software-rasteriser/src/image.c).

## Common mistakes

- **Dividing before clipping.** Things behind the camera appear upside down. Test with a ground that goes under the camera.
- **Multiplying in the wrong order.** With column vectors, `T * R * S` stretches first. When an object turns about the wrong point, the translation came too early.
- **Taking the normals through the model matrix.** It looks right until something is stretched by different amounts.
- **Interpolating the texture with the coordinates of the screen.** The texture bends at the diagonal of each rectangle, and it swims when the camera moves.
- **Comparing edges with a tolerance.** A small tolerance paints shared edges twice, and the opposite one leaves holes. Whole numbers and an owner for each edge need none.
- **Not making the interpolated normal 1 long again.** The middle of two unit vectors is shorter than 1, and the highlights get weaker in the middle of the triangles.
- **Adding sRGB values.** Two lights that overlap become too bright at once, and the borders get a dark line.

## Check yourself

1. Where does the point $(0, 0, 2)$, behind the camera of the first example, land when it is divided by its $w$? What tells that it is wrong?
2. A pixel has its middle exactly on the diagonal of a square that is cut from the top left to the bottom right. Which of the two triangles paints it?
3. Work out $\lambda$ and $\mu$ of the first example at the pixel in the column 5 and the row 6, and compare the depth with the one of A, B and C.
4. Run the program with `--show overdraw`, with and without `--keep-back-faces`. Why do the dunes change and the ground does not?
5. In `bus-stop.scene`, change the near plane from 0.1 to 8. What disappears, and which triangles does the program say were clipped?

## References

- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. Wellesley, MA: A K Peters, 2009. The viewing transformations, the pipeline and the shading, with the same steps
  as here.
- GORTLER, S. J. Foundations of 3D computer graphics. Cambridge, MA: MIT Press, 2012. Why $1 / w$ is the number to interpolate, and the frames of a scene.
- HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014. A rasteriser and a ray caster built side by side.
- PHONG, B. T. Illumination for computer generated pictures. Communications of the ACM, v. 18, n. 6, p. 311-317, 1975. The highlight and the interpolated normals.
- SUTHERLAND, I. E.; HODGMAN, G. W. Reentrant polygon clipping. Communications of the ACM, v. 17, n. 1, p. 32-42, 1974. One plane after the other.
- PINEDA, J. A parallel algorithm for polygon rasterization. In: SIGGRAPH '88, p. 17-20, 1988. The edge functions and their increments.
- MICROSOFT. Rasterization rules. The top-left rule of Direct3D, with drawings.
- W3C. CSS Color Module Level 4. The formulas of sRGB.

The details of the records are in the [computer graphics references](../../docs/references/computer-graphics.md).
