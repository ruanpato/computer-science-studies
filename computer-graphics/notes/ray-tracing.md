**English** · [Português](ray-tracing.pt-BR.md)

# Ray tracing

A rasteriser asks, for each triangle, which pixels it covers. A ray tracer asks, for each pixel, what can be seen there. It follows the light backwards: from the
eye through the pixel to the first surface, and from that surface to the lamps, to what it reflects and to what is behind it. Shadows, mirrors and glass are not special cases
then. They are the same question with another ray.

**Before reading:** vectors and the dot product, and the light of a point in [The graphics pipeline](graphics-pipeline.md#the-light-of-a-point), which is the same here.
**In this repository:** [ray-tracer](../ray-tracer/README.md) does each step below in C, and draws the scenes of the [software rasteriser](../software-rasteriser/README.md).

## A ray, and where it meets a sphere

A ray is a starting point $\mathbf{o}$ and a direction $\mathbf{d}$. Its points are $`\mathbf{o} + t\,\mathbf{d}`$ with $t > 0$, so "where does it meet the shape" is a question about one
number. The first thing that the ray meets is the one with the smallest positive $t$.

### How it works

**The camera.** The picture is a window one step in front of the eye. With the unit vectors $\mathbf{a}$ ahead, $\mathbf{r}$ to the right and $\mathbf{u}$ up, a vertical angle $\theta$ and an
aspect $w / h$, the ray through the place $(x, y)$ of the picture, both from 0 to 1 and with $y$ down, has the direction

```math
\mathbf{d} = \mathbf{a} + (2x - 1) \tan\tfrac{\theta}{2}\, \tfrac{w}{h}\, \mathbf{r} + (1 - 2y) \tan\tfrac{\theta}{2}\, \mathbf{u}
```

It is not made 1 long. In this way $t$ is the distance to the plane of the eye, which is the depth that the z-buffer of a rasteriser has.

**A sphere** of radius $R$ about the origin is $\mathbf{p} \cdot \mathbf{p} = R^2$. Putting the point of the ray there gives a quadratic equation in $t$:

```math
(\mathbf{d} \cdot \mathbf{d})\, t^2 + 2 (\mathbf{o} \cdot \mathbf{d})\, t + (\mathbf{o} \cdot \mathbf{o} - R^2) = 0
```

No solution: the ray passes beside it. Two: it goes in at the smaller $t$ and out at the larger one. When only the larger one is positive, the ray starts inside. The normal at a point of the sphere is
the way from the middle to that point.

**A plane** $y = 0$ is even shorter: $t = -o_y / d_y$.

**Anything that was moved, turned or stretched** is met in its own frame. The inverse of its matrix takes $\mathbf{o}$ and $\mathbf{d}$ there, and $t$ is the same on both sides, because the matrix is
linear and $\mathbf{d}$ is not made 1 long in between. So the program knows one sphere and one plane.

### Worked example

This is the scene [one-ray.scene](../ray-tracer/scenes/one-ray.scene). A ball of radius 1 lies on the ground $y = 0$, with its middle at $(0, 1, 0)$. The eye is at $(0, 0.4, 4.8)$ and looks along
$(0, 0, -1)$, so this is the direction of the ray in the middle of the picture.

1. Seen from the middle of the ball, the ray starts at $\mathbf{o} = (0, -0.6, 4.8)$. Then $\mathbf{o} \cdot \mathbf{d} = -4.8$ and $\mathbf{o} \cdot \mathbf{o} - 1 = 0.36 + 23.04 - 1 = 22.4$.
2. $`t^2 - 9.6\, t + 22.4 = 0`$ gives $t = 4.8 \pm \sqrt{23.04 - 22.4} = 4.8 \pm 0.8$, so the ray goes in at $t = 4$ and would come out at $t = 5.6$.
3. The point is $P = (0, 0.4, 0.8)$, and the normal there is $P$ minus the middle: $\mathbf{n} = (0, -0.6, 0.8)$, which already has length 1.

### The digits that get lost

The formula of school is $t = (b \pm \sqrt{b^2 - c})$, with $b = -\mathbf{o} \cdot \mathbf{d}$ and $c = \mathbf{o} \cdot \mathbf{o} - R^2$. For a marble of 1 centimetre at 100 kilometres, $b^2$ and
$\mathbf{o} \cdot \mathbf{o}$ are both $10^{10}$, and their difference is $10^{-4}$. A `double` has about 16 digits, so two are left, and the marble gets steps. The nearest point of the line to the
middle, $`\mathbf{m} = \mathbf{o} + b\,\mathbf{d}`$ for a direction of length 1, is small itself, and $R^2 - \mathbf{m} \cdot \mathbf{m}$ is the same number with nearly all of its digits.

### In the code

`camera_ray` in [tracer.c](../ray-tracer/src/tracer.c); `hit_sphere` and `hit_plane` in [ray.c](../ray-tracer/src/ray.c); the step into the frame of the object in `hit_piece`, in
[tree.c](../ray-tracer/src/tree.c).

## A ray and a triangle

Look along the ray. The triangle is flat now, the ray is one point, and the question is the one of the rasteriser: is the point inside? The same edge functions answer it.

### How it works

For each corner, take the way $\mathbf{a}$ from the start of the ray to it, and the cross product $\mathbf{a} \times \mathbf{d}$. Moving the corner along the ray does not change that product, so it says where
the corner is for who looks along the ray. Two of its three numbers are enough: the ones across the axis where $\mathbf{d}$ is longest. The ray itself is at $(0, 0)$. With the corners at $A$, $B$ and $C$ in that drawing,

```math
E_{BC} = B_x C_y - B_y C_x, \qquad E_{CA} = C_x A_y - C_y A_x, \qquad E_{AB} = A_x B_y - A_y B_x
```

When all three have the same sign, or are 0, the ray goes through the triangle. Divided by their sum they are the barycentric coordinates, which give the point, the normal and the place in the texture.

### Worked example

The corners are $(0, 0, 0)$, $(4, 0, 0)$ and $(0, 4, 0)$, and the ray starts at $(1, 1, 3)$ and goes along $(0, 0, -1)$. From there the corners are at $(-1, -1, -3)$, $(3, -1, -3)$ and $(-1, 3, -3)$. For this
direction the first two numbers of the cross product are $(-y, x)$:

| | $A$ | $B$ | $C$ |
|---|---|---|---|
| In the drawing | $(1, -1)$ | $(1, 3)$ | $(-3, -1)$ |

$E_{BC} = 1 \cdot (-1) - 3 \cdot (-3) = 8$, $E_{CA} = (-3)(-1) - (-1) \cdot 1 = 4$ and $E_{AB} = 1 \cdot 3 - (-1) \cdot 1 = 4$. The sum is 16, so the point has $1/2$ of the first corner and $1/4$ of each of the other two:
$(1, 1, 0)$, at $t = 3$.

### No gap between two triangles

A ray that goes exactly between two triangles must meet one of them, or a closed box has holes. Each corner gets one place in the drawing, whatever the triangle that asks. For the edge that they share, both triangles work out
the same two products and subtract them in the opposite order, so the results are opposite numbers, to the last bit. Rounding never turns a smaller product into a larger one, so a sign that is not 0 is right. If one triangle
says "outside this edge", the other one says "inside". This is the idea of Woop, Benthin and Wald, who call the test watertight.

### In the code

`hit_triangle` in [ray.c](../ray-tracer/src/ray.c). The program takes both sides of a triangle, because a ray may be inside a box of glass.

## Shadows

A lamp lights a point when nothing is between them. So from the point $P$, send a ray to the lamp, and look for anything opaque on the way. For a lamp the search ends at its distance, and a wall behind the lamp does not count. For the sun
it has no end. Any hit will do, not the first one, and the search stops there.

### Worked example

Back to the ball. Half of what it shows is a reflection, so the ray goes on. With $\mathbf{v} = (0, 0, 1)$ from $P$ back to the eye, the mirror direction is

```math
\mathbf{r} = 2 (\mathbf{n} \cdot \mathbf{v})\, \mathbf{n} - \mathbf{v} = 2 \cdot 0.8 \cdot (0, -0.6, 0.8) - (0, 0, 1) = (0, -0.96, 0.28)
```

It goes down. The ground is at $t = 0.4 / 0.96 = 0.4167$, and the point there is $Q = (0, 0, 0.8 + 0.4167 \cdot 0.28) = (0, 0, 0.9167)$.

The sun is in the direction $\mathbf{l} = (0, 0.8, -0.6)$. Is $Q$ in its light? Seen from the middle of the ball, $Q$ is at $(0, -1, 0.9167)$. Now $\mathbf{o} \cdot \mathbf{l} = -0.8 - 0.55 = -1.35$ and
$\mathbf{o} \cdot \mathbf{o} - 1 = 0.8403$, so $t = 1.35 \pm \sqrt{1.8225 - 0.8403} = 1.35 \pm 0.991$. Both are positive: the ball is in the way, and $Q$ has only the ambient light, $0.2$.

The ball is black, and the light of its own is 0. The pixel gets half of the light of $Q$, which is $0.1$, the level 89 of sRGB. Without the shadow ray $Q$ would have $0.2 + 0.8 \cdot 0.8 = 0.84$, the pixel $0.42$, and that is the level 173.

```mermaid
flowchart LR
    E[eye] -->|camera ray<br>t = 4| P[ball at P<br>0.5 of what it reflects]
    P -->|reflected ray<br>t = 0.4167| Q[ground at Q<br>ambient light 0.2]
    Q -->|shadow ray<br>blocked at t = 0.36| S[sun]
```

### The surface that shades itself

The point $P$ was rounded. On paper it is on the ball, and in the computer it may be $10^{-16}$ inside it. A ray that starts there meets the ball at once, at a tiny positive $t$. In the picture many points of a surface that is
in the light get a shadow from the surface itself, and it looks as if it had spots. The name in English is shadow acne.

The cure is to start a little way out, along the normal of the surface. Too little does not help, and too much makes shadows that do not touch their objects. The rounding error grows with the size of the coordinates, so
the step has to grow with them too. Here it is $10^{-9} (1 + |P|)$: a millionth of a millimetre near the origin, which is still far more than the error, and far less than what a pixel sees.

A reflected ray that starts inside the ball meets the ball again, which is the same mistake with another face. Try `--no-offset` with the scene of the example, and the pixel in the middle becomes the level 44.

### In the code

`light_that_arrives` and `outside_of` in [tracer.c](../ray-tracer/src/tracer.c).

## Mirrors, and when to stop

A mirror that gives back the share $k$ of the light has the colour

```math
L = (1 - k)\, L_\text{own} + k\, L(\mathbf{r})
```

where $L(\mathbf{r})$ is what the program returns for the ray in the mirror direction. It is the same function, which calls itself. This is what Whitted's paper of 1980 added to the ray casting that was known: the tree of rays.

Two mirrors face to face never end. Each bounce multiplies the light by $k$, so after $n$ of them at most $k^n$ of the pixel is missing: with $k = 0.9$ and 16 bounces that is still 19%, and it can be seen, so the choice of what a mirror shows at the limit matters.
Here it shows its own colour, as if it were painted. Black would be simpler, and a hall of mirrors would get dark at its end.

### Worked example

On the ground there is a half mirror of the colour 1, and above it a half mirror that is black, under an ambient light of 1. A ray goes to and fro between them. With the limit at 0, 1, 2 and 3 bounces it gets

```math
1, \qquad \tfrac12 + \tfrac12 \cdot 0 = \tfrac12, \qquad \tfrac12 + \tfrac14 \cdot 1 = \tfrac34, \qquad \tfrac12 + \tfrac14 \left( \tfrac12 + \tfrac12 \cdot 0 \right) = \tfrac58
```

and goes on to $1/2 + 1/8 + 1/32 + \dots = 2/3$.

## Glass

Light that enters glass gets slower and changes its direction. The index $\eta$ says how much slower: about 1 for air, and 1.5 for common glass.

### How it works

**The direction** comes from the law of Snell, with the angles to the normal on the two sides:

```math
\eta_1 \sin \theta_1 = \eta_2 \sin \theta_2
```

With the ratio $\eta = \eta_1 / \eta_2$, a direction $\mathbf{d}$ of length 1 and the normal $\mathbf{n}$ on the side that it comes from, the new direction is

```math
\mathbf{t} = \eta\, \mathbf{d} + \left( \eta \cos\theta_1 - \cos\theta_2 \right) \mathbf{n}, \qquad \cos\theta_2 = \sqrt{1 - \eta^2 (1 - \cos^2\theta_1)}
```

When the number under the root is negative there is no such angle: all the light is reflected. It happens only on the way out, beyond the angle whose sine is $1/1.5$, which is 41.8°. This is why a glass ball has a bright ring.

**How much** is reflected depends on the angle. For the two ways in which light can swing, the equations of Fresnel give

```math
F = \frac12 \left[ \left( \frac{\eta \cos\theta_1 - \cos\theta_2}{\eta \cos\theta_1 + \cos\theta_2} \right)^2 + \left( \frac{\eta \cos\theta_2 - \cos\theta_1}{\eta \cos\theta_2 + \cos\theta_1} \right)^2 \right]
```

and the rest goes through. Each ray that meets glass becomes two, so the tree of rays has branches, and $n$ bounces can cost $2^n$ rays.

### Worked example

A ray meets glass with $\cos\theta_1 = 0.8$, so $\sin\theta_1 = 0.6$. Inside, $\sin\theta_2 = 0.6 / 1.5 = 0.4$ and $\cos\theta_2 = 0.9165$. The two fractions are $-0.3832 / 1.4498 = -0.2643$ and
$-0.1890 / 1.4110 = -0.1339$, so $F = (0.0699 + 0.0179) / 2 = 0.044$. Glass reflects 4% of the light when one looks straight at it, not much more at 37°, and nearly all of it along the surface: a window is a mirror from the side.

### In the code

`refract_ray`, `reflected_share` and `glass_light` in [tracer.c](../ray-tracer/src/tracer.c). Along the way a colour of the glass multiplies the light at each surface, going in and coming out.

## Asking few shapes

The bus stop has 26,768 triangles and the picture 256,000 pixels. To ask each triangle for each ray is seven billion questions, before the first shadow. Nearly all of the answers are no, and a box around many triangles says so once.

### How it works

Put a box around all the shapes. Split them in two groups, each one with a box of its own, and go on until a group has a few. To follow a ray:

```text
first hit of a ray in a node:
    if the ray misses the box, or enters it behind the best hit so far: nothing
    if the node is a leaf: ask its shapes
    otherwise: look in the child whose box the ray enters first, then in the other
```

The order matters. A hit in the nearer child makes the limit shorter, and often the other child is behind it.

**Where to split.** A random ray that goes through a box also goes through a smaller one inside it with a probability that is the ratio of their surfaces. So with $S$ for the surface, and the cost of one box or one shape as the unit,
a leaf with $n$ shapes costs $n$, and a split into $n_L$ and $n_R$ costs

```math
2 + \frac{S_L}{S}\, n_L + \frac{S_R}{S}\, n_R
```

The program tries the borders between 16 slices along each axis and takes the cheapest one. This estimate is called the surface area heuristic. Goldsmith and Salmon chose the groups with it in 1987, and Wald wrote of the slices in 2007.

### Worked example

Four cubes of side 1 stand in a row, at $x = 0$, $1$, $10$ and $11$. The box around them is 12 by 1 by 1, with $S = 2 (12 + 1 + 12) = 50$. As a leaf it costs 4. Split in the gap, each side is 2 by 1 by 1, with
$S = 2 (2 + 1 + 2) = 10$, and it costs $2 + \frac{10}{50} \cdot 2 + \frac{10}{50} \cdot 2 = 2.8$. Split after the first cube, the sides have the surfaces $6$ and $2 (11 + 1 + 11) = 46$, and the cost is
$2 + \frac{6}{50} + \frac{46}{50} \cdot 3 = 4.88$: worse than no split. A large empty box is what one pays for, so the best split is at the gap.

### Cost

A good tree of $n$ shapes is about $\log_2 n$ deep, and a ray goes down a few of its branches. Nothing promises it: in the worst case a ray meets all the boxes. With the triangles of the bus stop the tree has 24 levels, and a ray asks
23.5 boxes and 2.9 triangles of the 26,768 on average. A rasteriser visits each triangle once, whatever the picture size, and then each pixel that it covers. So a ray tracer pays by the pixel and by the ray, and nearly nothing by the triangle.

### In the code

`build_node`, `split` and `search` in [tree.c](../ray-tracer/src/tree.c). With `--show work` the picture is how many boxes and shapes each pixel asked.

## Many rays in a pixel

One ray in the middle of a pixel says what is in its middle. On the border of a ball the pixel is either ball or background, and the border has steps. With 3 by 3 rays the pixel gets the mean of nine, in linear light, as
[in the rasteriser](graphics-pipeline.md#adding-light-needs-linear-numbers). A graphics card can work out the
light once for all the samples of a triangle in a pixel. A ray tracer follows each ray to its end.

No ray needs to know about another, so the rows of the picture can be shared among threads. Each one takes the next row that nobody has, because a row of sky costs much less than a row of glass. The order in which they finish does not
change the picture: each pixel is written once, by the thread that has its row.

## Common mistakes

- **Starting the new ray exactly on the surface.** Spots in the light, and mirrors with noise. Look at a large ground in the sun.
- **Making the direction 1 long in the frame of the object.** Then $t$ is in other units, and a stretched sphere is in front of what is in front of it.
- **Looking for shadows beyond the lamp.** A ceiling above the lamp makes everything dark.
- **Taking the smaller root only.** From inside a ball it is negative, and the ball of glass has no far side.
- **Not turning the normal and the ratio on the way out.** The ball of glass becomes a ball of something that does not exist, and nothing is ever reflected inside it.
- **Stopping the mirrors at a limit that nobody sees.** Test with two mirrors face to face, and count the rays.
- **A tree whose boxes are exactly as large as the shapes.** A flat triangle has a flat box, and rounding can lose it. A small margin costs nothing.

## Check yourself

1. The eye of the example goes up to $(0, 1.6, 4.8)$ and looks in the same direction. Where does the ray meet the ball, and what does the pixel show?
2. Move the sun of the example so that $Q$ is in the light. Which directions with $x = 0$ will do? Change the scene and look.
3. At which angle to the normal does light leave a flat pane of glass, if it came in at 60°? Does the index matter?
4. Run `--bounces 1`, `2` and `3` on `two-mirrors.scene`. How many hats are there each time, and why?
5. Why does the search for a shadow stop at any hit, and the one for a mirror does not?

## References

- WHITTED, T. An improved illumination model for shaded display. Communications of the ACM, v. 23, n. 6, p. 343-349, 1980. The tree of rays: shadows, mirrors and glass in one recursive function.
- SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. Wellesley, MA: A K Peters, 2009. The chapter on ray tracing, from the camera to the mirror.
- HUGHES, J. F. et al. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014. A ray caster and a rasteriser side by side.
- WOOP, S.; BENTHIN, C.; WALD, I. Watertight ray/triangle intersection. Journal of Computer Graphics Techniques, v. 2, n. 1, p. 65-82, 2013. The test without gaps, also for numbers with fewer digits.
- GOLDSMITH, J.; SALMON, J. Automatic creation of object hierarchies for ray tracing. IEEE Computer Graphics and Applications, v. 7, n. 5, p. 14-20, 1987. The surface of the boxes as the cost.
- WALD, I. On fast construction of SAH-based bounding volume hierarchies. In: 2007 IEEE Symposium on Interactive Ray Tracing, p. 33-40, 2007. The slices.

The details of the records are in the [computer graphics references](../../docs/references/computer-graphics.md).
