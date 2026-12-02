/* Stirling numbers of the first kind, unsigned, written c(n, k), and of the second kind, S(n, k), in three
 * ways: plain recursion, recursion with a table of the results, and loops. Every result wraps modulo 2^64,
 * which no value of the rows below reaches. */
#ifndef STIRLING_H
#define STIRLING_H

#include <stdint.h>

enum { FIRST_KIND = 1, SECOND_KIND = 2 };
enum { RECURSIVE = 1, MEMOISED = 2, ITERATIVE = 3 };

/* The last row of each kind whose values all fit in an unsigned 64-bit integer, the largest of the two, and
 * the number of rows the plain recursion is asked for. */
enum { FIRST_KIND_ROWS = 21, SECOND_KIND_ROWS = 26, MAX_ROWS = 26, RECURSIVE_ROWS = 16 };

/* triangle[n][k] holds the value of row n and column k. A row has 32 places, so that the assembly reaches
 * it with a shift. fill_triangle leaves in it rows 1 to `rows`. */
extern uint64_t triangle[MAX_ROWS + 1][32];

/* How many times stirling1, stirling2 and stirling_memo were called since the last fill_triangle. */
extern uint32_t stirling_calls;

/* c(n, k) and S(n, k) by the recurrence, without remembering results. */
uint64_t stirling1(int32_t n, int32_t k);
uint64_t stirling2(int32_t n, int32_t k);

/* Either kind by the same recurrence, with every result kept in `triangle`, where 0 means "not yet". */
uint64_t stirling_memo(int32_t n, int32_t k, int32_t kind);

/* Rows 1 to `rows` of a triangle, each row from the one above it. */
void fill_iterative(int32_t kind, int32_t rows);

/* Rows 1 to `rows` of a triangle by any of the three methods, starting from an empty table. */
void fill_triangle(int32_t kind, int32_t method, int32_t rows);

/* The plain recursion on 32-bit integers, without the count of calls: rows up to 13 and 15 fit. */
int32_t stirling1_word(int32_t n, int32_t k);
int32_t stirling2_word(int32_t n, int32_t k);

#endif
