// What the tests share. CHECK counts a condition and prints the ones that fail, and `passed` prints the
// sentence of a test when all of its checks held.
#ifndef CHECK_H
#define CHECK_H

#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "vec.h"

extern int failures;

#define CHECK(condition) check(condition, __FILE__, __LINE__, #condition)
#define CHECK_NEAR(value, expected, tolerance)                                                               \
    check_near(value, expected, tolerance, __FILE__, __LINE__, #value)
#define CHECK_VECTOR(value, expected, tolerance)                                                             \
    check_vector(value, expected, tolerance, __FILE__, __LINE__, #value)

void check(bool held, const char *file, int line, const char *text);
void check_near(double value, double expected, double tolerance, const char *file, int line,
                const char *text);
void check_vector(vec3 value, vec3 expected, double tolerance, const char *file, int line, const char *text);
void passed(const char *sentence);

// Numbers that are always the same ones: from `least` to `most`, and between 0 and 1 for the second function.
int random_between(int least, int most);
double random_share(void);

// Writes a file to build/checked/ and returns its name, which lasts until the next call for the same `slot`,
// 0 or 1.
const char *write_file(int slot, const char *name, const char *text);

void test_maths(void);
void test_files(void);
void test_coverage(void);
void test_pipeline(void);

#endif
