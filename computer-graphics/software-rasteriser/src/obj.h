// Reads the part of the OBJ format that describes polygons: `v`, `vt`, `vn`, `f`, `usemtl` and `mtllib`, with
// the numbers of the vertices counted from the first one or, when they are negative, back from the last one.
// The names of objects and groups, the smoothing groups, the lines and the points are passed over; any other
// word is an error. A polygon becomes a fan of triangles about its first corner, so it has to be convex.
//
// Of an MTL file it reads `newmtl`, `Kd`, `Ks` and `Ns`. The colours are in sRGB, as
// computer-graphics/threejs-scene writes them.
#ifndef OBJ_H
#define OBJ_H

#include "scene.h"

// The materials of the file go to the scene, except the ones whose name it already has. `first` is the
// material of the faces before the first `usemtl`, or -1 for a grey one. When it returns false there is
// nothing to free in `shape`.
bool load_obj(const char *path, scene *world, int first, mesh *shape, error *problem);

#endif
