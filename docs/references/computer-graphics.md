# Computer graphics: references

The books come from the bibliography of the course on computer graphics. Each ISBN-13 was found in the
records named under "Checked", for the edition given, and its check digit was computed again. Where a
record gives another year or publisher than the bibliography, the table says so. The papers were found in
[Crossref](https://www.crossref.org/) by their DOI. The scene uses three.js release r187, and the study pages are
read with the documentation of r110.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `shirley2009` | SHIRLEY, P.; MARSCHNER, S. Fundamentals of computer graphics. 3. ed. Wellesley, MA: A K Peters, 2009. | 978-1-56881-469-8 | 2026-11-30, [Open Library](https://openlibrary.org/books/OL23392776M) (3rd ed., A K Peters, Wellesley, MA, 2009, this ISBN; by Peter Shirley and Stephen R. Marschner, with Michael Ashikhmin and others) and [Google Books](https://books.google.com/books?vid=ISBN9781568814698) (edition 3, revised, CRC Press, 2009) | transformations, viewing and shading: [scenes in three.js](../../computer-graphics/notes/three-js-scenes.md), [the graphics pipeline](../../computer-graphics/notes/graphics-pipeline.md); rays, spheres and mirrors: [ray tracing](../../computer-graphics/notes/ray-tracing.md) |
| `angel2012` | ANGEL, E.; SHREINER, D. Interactive computer graphics: a top-down approach with shader-based OpenGL. 6. ed. Boston: Addison-Wesley, 2012. | 978-0-13-254523-5 | 2026-11-30, [Open Library](https://openlibrary.org/books/OL24808684M) (6th ed., Addison-Wesley, Boston, 2012, this ISBN) and [Google Books](https://books.google.com/books?vid=ISBN9780132545235) (edition 6, Addison-Wesley, 2012, Pearson international edition); the bibliography gives 2011 | the pipeline of a scene, the camera and lighting: [scenes in three.js](../../computer-graphics/notes/three-js-scenes.md) |
| `hughes2014` | HUGHES, J. F.; VAN DAM, A.; MCGUIRE, M.; SKLAR, D. F.; FOLEY, J. D.; FEINER, S. K.; AKELEY, K. Computer graphics: principles and practice. 3. ed. Addison-Wesley, 2014. | 978-0-321-39952-6 | 2026-11-30, [Open Library](https://openlibrary.org/books/OL27151110M) (third edition, Addison-Wesley, 2014, this ISBN, with the seven authors) and [Google Books](https://books.google.com/books?vid=ISBN9780321399526) (Addison-Wesley, 2014); the records give no city, and the bibliography gives 2013 | scene graphs, transformations and the camera: [scenes in three.js](../../computer-graphics/notes/three-js-scenes.md), [the graphics pipeline](../../computer-graphics/notes/graphics-pipeline.md); a ray caster beside a rasteriser: [ray tracing](../../computer-graphics/notes/ray-tracing.md) |
| `gortler2012` | GORTLER, S. J. Foundations of 3D computer graphics. Cambridge, MA: MIT Press, 2012. | 978-0-262-01735-0 | 2026-11-30, [Open Library](https://openlibrary.org/books/OL25086855M) (MIT Press, Cambridge, MA, 2012, this ISBN) and [Google Books](https://books.google.com/books?vid=ISBN9780262017350) (MIT Press, 2012) | frames, rotations and projection: [scenes in three.js](../../computer-graphics/notes/three-js-scenes.md), [the graphics pipeline](../../computer-graphics/notes/graphics-pipeline.md) |
| `dunn2011` | DUNN, F.; PARBERRY, I. 3D math primer for graphics and game development. 2. ed. Natick, MA: A K Peters, 2011. | 978-1-56881-723-1 | 2026-11-30, [Open Library](https://openlibrary.org/books/OL25075519M) (2nd ed., A K Peters, Natick, MA, 2011, this ISBN) and [Google Books](https://books.google.com/books?vid=ISBN9781568817231) (edition 2, revised, CRC Press, 2011) | vectors, matrices, rotations and spherical coordinates: [scenes in three.js](../../computer-graphics/notes/three-js-scenes.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `sutherland1974` | SUTHERLAND, I. E.; HODGMAN, G. W. Reentrant polygon clipping. Communications of the ACM, v. 17, n. 1, p. 32-42, 1974. | 10.1145/360767.360802 | 2026-12-03, Crossref (title, authors, volume, number, pages and year) | clipping against the planes of the view: [the graphics pipeline](../../computer-graphics/notes/graphics-pipeline.md) |
| `phong1975` | PHONG, B. T. Illumination for computer generated pictures. Communications of the ACM, v. 18, n. 6, p. 311-317, 1975. | 10.1145/360825.360839 | 2026-12-03, Crossref (title, author, volume, number, pages and year) | the light of a point and the interpolation of the normals: [the graphics pipeline](../../computer-graphics/notes/graphics-pipeline.md) |
| `pineda1988` | PINEDA, J. A parallel algorithm for polygon rasterization. In: Proceedings of the 15th annual conference on computer graphics and interactive techniques (SIGGRAPH '88), p. 17-20, 1988. | 10.1145/54852.378457 | 2026-12-03, Crossref (title, author, proceedings, pages and year) | edge functions: [the graphics pipeline](../../computer-graphics/notes/graphics-pipeline.md) |
| `whitted1980` | WHITTED, T. An improved illumination model for shaded display. Communications of the ACM, v. 23, n. 6, p. 343-349, 1980. | 10.1145/358876.358882 | 2026-12-03, Crossref (title, author, volume, number, pages and year) | shadows, mirrors and glass in one recursive function: [ray tracing](../../computer-graphics/notes/ray-tracing.md) |
| `goldsmith1987` | GOLDSMITH, J.; SALMON, J. Automatic creation of object hierarchies for ray tracing. IEEE Computer Graphics and Applications, v. 7, n. 5, p. 14-20, 1987. | 10.1109/MCG.1987.276983 | 2026-12-03, Crossref (title, authors, volume, number, pages and year) | the surface of the boxes as the cost of a tree: [ray tracing](../../computer-graphics/notes/ray-tracing.md) |
| `wald2007` | WALD, I. On fast construction of SAH-based bounding volume hierarchies. In: 2007 IEEE Symposium on Interactive Ray Tracing, p. 33-40, 2007. | 10.1109/RT.2007.4342588 | 2026-12-03, Crossref (title, author, proceedings, pages and year) | building the tree with slices: [ray tracing](../../computer-graphics/notes/ray-tracing.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `threejs-docs` | THREE.JS AUTHORS. three.js documentation. | <https://github.com/mrdoob/three.js/tree/r110/docs>, release r110: the pages of `Object3D`, `Group`, `PerspectiveCamera`, `HemisphereLight`, `DirectionalLight`, `MeshLambertMaterial`, `Clock`, `AnimationMixer`, `AnimationAction` and `OrbitControls` | 2026-11-30 | what each call of the scene does: [scenes in three.js](../../computer-graphics/notes/three-js-scenes.md) and the works of [computer graphics](../../computer-graphics/README.md) |
| `threejs-r187` | THREE.JS AUTHORS. three.js documentation. | <https://threejs.org/docs/>, read for release r187, whose source, with the same comments, is <https://github.com/mrdoob/three.js/tree/r187/src>: the pages of `Object3D`, `BoxGeometry`, `CylinderGeometry`, `SphereGeometry`, `DataTexture`, `MeshLambertMaterial`, `DirectionalLight`, `HemisphereLight`, `Timer`, `AnimationMixer`, `QuaternionKeyframeTrack` and `OrbitControls` | 2026-12-02 | what each call of [threejs-scene](../../computer-graphics/threejs-scene/README.md) does: [scenes in three.js](../../computer-graphics/notes/three-js-scenes.md) |
| `chrome-devtools` | CHROME DEVTOOLS TEAM. Chrome DevTools Protocol. | <https://chromedevtools.github.io/devtools-protocol/>, which shows no version; the `node` image runs Chromium 156 | 2026-12-02 | the browser tests of [threejs-scene](../../computer-graphics/threejs-scene/README.md) |
| `threejs-examples` | THREE.JS AUTHORS. three.js examples: `webgl_animation_skinning_morph` and `webgl_animation_cloth`. MIT License. | <https://github.com/mrdoob/three.js/tree/r110/examples>, release r110, with the [licence](https://github.com/mrdoob/three.js/blob/r110/LICENSE) | 2026-11-30 | the examples the GUI and the ground of [threejs-scene](../../computer-graphics/threejs-scene/README.md) adapt |
| `d3d-rules` | MICROSOFT. Rasterization rules. | <https://learn.microsoft.com/en-us/windows/win32/direct3d11/d3d10-graphics-programming-guide-rasterizer-stage-rules>, which shows no version | 2026-12-03 | the pixels on the edge of a triangle: [the graphics pipeline](../../computer-graphics/notes/graphics-pipeline.md) |
| `css-color-4` | W3C. CSS Color Module Level 4. Candidate Recommendation Draft, 1 December 2026. | <https://www.w3.org/TR/css-color-4/> | 2026-12-03 | the formulas of sRGB: [the graphics pipeline](../../computer-graphics/notes/graphics-pipeline.md) |
| `woop2013` | WOOP, S.; BENTHIN, C.; WALD, I. Watertight ray/triangle intersection. Journal of Computer Graphics Techniques, v. 2, n. 1, p. 65-82, 2013. | <https://jcgt.org/published/0002/01/05/>; title, authors, volume, number, pages and year in the record of the page, which has no DOI | 2026-12-03 | triangles without a gap between them: [ray tracing](../../computer-graphics/notes/ray-tracing.md) |
| `netpbm-ppm` | NETPBM PROJECT. PPM format specification. Updated 7 November 2025. | <https://netpbm.sourceforge.net/doc/ppm.html> | 2026-12-03 | the pictures of [software-rasteriser](../../computer-graphics/software-rasteriser/README.md) |
| `bourke-obj` | BOURKE, P. Object files (.obj). | <https://paulbourke.net/dataformats/obj/>, which shows no version | 2026-12-03 | the meshes of [software-rasteriser](../../computer-graphics/software-rasteriser/README.md) |
| `mdn-raf` | MOZILLA. MDN Web Docs: Window: requestAnimationFrame() method. | <https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame>, which shows no version | 2026-11-30 | the render loop: [scenes in three.js](../../computer-graphics/notes/three-js-scenes.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

None.
