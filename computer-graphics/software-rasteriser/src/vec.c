#include "vec.h"

#include "numbers.h"

mat4 identity(void) {
    return (mat4){{{1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}}};
}

mat4 matrix_product(const mat4 *a, const mat4 *b) {
    mat4 product;
    for (int row = 0; row < 4; row++) {
        for (int column = 0; column < 4; column++) {
            double sum = 0;
            for (int i = 0; i < 4; i++) {
                sum += a->at[row][i] * b->at[i][column];
            }
            product.at[row][column] = sum;
        }
    }
    return product;
}

mat4 translation(vec3 by) {
    return (mat4){{{1, 0, 0, by.x}, {0, 1, 0, by.y}, {0, 0, 1, by.z}, {0, 0, 0, 1}}};
}

mat4 scaling(vec3 by) {
    return (mat4){{{by.x, 0, 0, 0}, {0, by.y, 0, 0}, {0, 0, by.z, 0}, {0, 0, 0, 1}}};
}

mat4 rotation(vec3 degrees) {
    double sx = sine(degrees.x), cx = cosine(degrees.x);
    double sy = sine(degrees.y), cy = cosine(degrees.y);
    double sz = sine(degrees.z), cz = cosine(degrees.z);
    mat4 about_x = {{{1, 0, 0, 0}, {0, cx, -sx, 0}, {0, sx, cx, 0}, {0, 0, 0, 1}}};
    mat4 about_y = {{{cy, 0, sy, 0}, {0, 1, 0, 0}, {-sy, 0, cy, 0}, {0, 0, 0, 1}}};
    mat4 about_z = {{{cz, -sz, 0, 0}, {sz, cz, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}}};
    mat4 x_and_y = matrix_product(&about_x, &about_y);
    return matrix_product(&x_and_y, &about_z);
}

mat4 look_at(vec3 eye, vec3 target, vec3 up) {
    vec3 back = normalize(subtract(eye, target));
    vec3 right = normalize(cross(up, back));
    vec3 above = cross(back, right);
    return (mat4){{{right.x, right.y, right.z, -dot(right, eye)},
                   {above.x, above.y, above.z, -dot(above, eye)},
                   {back.x, back.y, back.z, -dot(back, eye)},
                   {0, 0, 0, 1}}};
}

mat4 perspective(double degrees, double aspect, double near, double far) {
    double zoom = cosine(degrees / 2) / sine(degrees / 2);
    return (mat4){{{zoom / aspect, 0, 0, 0},
                   {0, zoom, 0, 0},
                   {0, 0, (near + far) / (near - far), 2 * near * far / (near - far)},
                   {0, 0, -1, 0}}};
}

vec4 transform(const mat4 *m, vec4 v) {
    const double(*at)[4] = m->at;
    return (vec4){at[0][0] * v.x + at[0][1] * v.y + at[0][2] * v.z + at[0][3] * v.w,
                  at[1][0] * v.x + at[1][1] * v.y + at[1][2] * v.z + at[1][3] * v.w,
                  at[2][0] * v.x + at[2][1] * v.y + at[2][2] * v.z + at[2][3] * v.w,
                  at[3][0] * v.x + at[3][1] * v.y + at[3][2] * v.z + at[3][3] * v.w};
}

vec3 transform_point(const mat4 *m, vec3 point) {
    vec4 v = transform(m, (vec4){point.x, point.y, point.z, 1});
    return (vec3){v.x, v.y, v.z};
}

vec3 transform_direction(const mat4 *m, vec3 direction) {
    vec4 v = transform(m, (vec4){direction.x, direction.y, direction.z, 0});
    return (vec3){v.x, v.y, v.z};
}

bool invert_affine(const mat4 *m, mat4 *inverse) {
    vec3 a = {m->at[0][0], m->at[1][0], m->at[2][0]}; // the columns of the 3x3 part
    vec3 b = {m->at[0][1], m->at[1][1], m->at[2][1]};
    vec3 c = {m->at[0][2], m->at[1][2], m->at[2][2]};
    vec3 moved = {m->at[0][3], m->at[1][3], m->at[2][3]};
    double determinant = dot(a, cross(b, c));
    if (!isfinite(determinant) || !isfinite(1 / determinant)) {
        return false;
    }
    // The rows of the inverse are cross products of the columns: each one is 1 along its own column and 0
    // along the other two.
    vec3 rows[3] = {cross(b, c), cross(c, a), cross(a, b)};
    *inverse = identity();
    for (int i = 0; i < 3; i++) {
        vec3 row = scale(rows[i], 1 / determinant);
        inverse->at[i][0] = row.x;
        inverse->at[i][1] = row.y;
        inverse->at[i][2] = row.z;
        inverse->at[i][3] = -dot(row, moved);
    }
    return true;
}

vec3 transform_normal(const mat4 *inverse, vec3 normal) {
    const double(*at)[4] = inverse->at;
    return (vec3){at[0][0] * normal.x + at[1][0] * normal.y + at[2][0] * normal.z,
                  at[0][1] * normal.x + at[1][1] * normal.y + at[2][1] * normal.z,
                  at[0][2] * normal.x + at[1][2] * normal.y + at[2][2] * normal.z};
}
