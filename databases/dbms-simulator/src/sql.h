// The SQL that the program understands, from text to a statement_t:
//
//   CREATE TABLE table (column INTEGER | TEXT, ...);
//   CREATE INDEX ON table (column);
//   INSERT INTO table VALUES (value, ...), ...;
//   SELECT * | COUNT(*) | column, ... FROM table [WHERE condition AND ...];
//   DELETE FROM table [WHERE condition AND ...];
//
// A condition is "column = value", with =, <>, <, <=, > or >=, or "column BETWEEN value AND value". A value
// is a whole number, a text between apostrophes, where '' is one apostrophe, or REPEAT('text', times). Words
// and names can be in small or capital letters, and a comment goes from -- to the end of the line.
#ifndef SQL_H
#define SQL_H

#include "table.h"
#include <stddef.h>

typedef enum {
    STATEMENT_CREATE_TABLE,
    STATEMENT_CREATE_INDEX,
    STATEMENT_INSERT,
    STATEMENT_SELECT,
    STATEMENT_DELETE
} statement_kind_t;

typedef struct {
    char column[LONGEST_NAME + 1];
    comparison_t comparison;
    value_t value;
} named_condition_t;

typedef struct {
    statement_kind_t kind;
    char table[LONGEST_NAME + 1];
    // CREATE TABLE has names and types; CREATE INDEX, one name; SELECT, names, and none of them for *.
    column_t columns[MOST_COLUMNS];
    int column_count;
    bool counts_rows; // SELECT COUNT(*)
    // INSERT: the values of the rows, one after the other.
    value_t *values;
    int value_count, row_count;
    named_condition_t *conditions;
    int condition_count;
    // The texts that the values point to.
    char **texts;
    int text_count;
} statement_t;

// Returns the length of the first statement of a text, up to its semicolon and including it, or 0 when the
// text ends before one. A semicolon in a text or in a comment does not count.
size_t sql_statement_length(const char *text);

// Says if there is nothing but spaces and comments.
bool sql_is_empty(const char *text);

// Reads one statement, with or without the semicolon. The caller frees it with sql_free(), also after false.
bool sql_parse(const char *text, statement_t *statement, db_error_t *error);
void sql_free(statement_t *statement);

#endif
