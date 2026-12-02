// Tests of the reader of SQL: where a statement ends, what it means, and texts that are not SQL.
#include "../src/sql.h"
#include "check.h"

static db_error_t error;

static void test_ends(void) {
    CHECK(sql_statement_length("SELECT 1; rest") == 9);
    CHECK(sql_statement_length("a 'b;''c;' d; e") == 13);
    CHECK(sql_statement_length("a -- no; not yet\n ;") == 19);
    CHECK(sql_statement_length("a 'never; ends") == 0 && sql_statement_length("a -- ;") == 0);
    CHECK(sql_statement_length("") == 0 && sql_statement_length(";") == 1);
    pass("a statement ends at its semicolon, and not at one in a text or in a comment");
}

static void test_meaning(void) {
    statement_t statement;
    CHECK_GOOD(sql_parse("insert INTO Pets VALUES (-5, 'it''s'), (9223372036854775807, REPEAT('a''b', 3));",
                         &statement, &error));
    CHECK(statement.kind == STATEMENT_INSERT && strcmp(statement.table, "pets") == 0);
    CHECK(statement.row_count == 2 && statement.value_count == 4);
    CHECK(statement.values[0].integer == -5 && statement.values[2].integer == INT64_MAX);
    CHECK(statement.values[1].length == 4 && memcmp(statement.values[1].text, "it's", 4) == 0);
    CHECK(statement.values[3].length == 9 && memcmp(statement.values[3].text, "a'ba'ba'b", 9) == 0);
    sql_free(&statement);
    CHECK_GOOD(
        sql_parse("SELECT a, b FROM t WHERE a BETWEEN 1 AND 5 AND b <> '' -- end", &statement, &error));
    CHECK(statement.kind == STATEMENT_SELECT && statement.column_count == 2 &&
          statement.condition_count == 3);
    CHECK(statement.conditions[0].comparison == GREATER_OR_EQUAL &&
          statement.conditions[0].value.integer == 1);
    CHECK(statement.conditions[1].comparison == LESS_OR_EQUAL && statement.conditions[1].value.integer == 5);
    CHECK(statement.conditions[2].comparison == NOT_EQUAL && statement.conditions[2].value.length == 0);
    sql_free(&statement);
    CHECK_GOOD(sql_parse("SELECT COUNT(*) FROM t", &statement, &error));
    CHECK(statement.counts_rows && statement.column_count == 0);
    sql_free(&statement);
    CHECK_GOOD(sql_parse("SELECT count FROM t", &statement, &error));
    CHECK(!statement.counts_rows && statement.column_count == 1);
    sql_free(&statement);
    pass("names are in small letters, '' is an apostrophe, and BETWEEN is two conditions");
}

static void test_errors(void) {
    static const char *const wrong[] = {
        "",
        "DROP TABLE t",
        "CREATE VIEW v",
        "CREATE TABLE t ()",
        "CREATE TABLE t (a REAL)",
        "CREATE TABLE t (a TEXT",
        "CREATE TABLE a_name_that_has_more_than_31_letters (a TEXT)",
        "CREATE INDEX t (a)",
        "INSERT INTO t VALUES (1), (1, 2)",
        "INSERT INTO t VALUES (9223372036854775808)",
        "INSERT INTO t VALUES (1.5)",
        "INSERT INTO t VALUES (12ab)",
        "INSERT INTO t VALUES ('a)",
        "INSERT INTO t VALUES (REPEAT('ab', 9000000))",
        "INSERT INTO t VALUES (REPEAT('ab', -1))",
        "SELECT FROM t",
        "SELECT * FROM t WHERE",
        "SELECT * FROM t WHERE a",
        "SELECT * FROM t WHERE a = b",
        "SELECT * FROM t WHERE a = 1 OR a = 2",
        "SELECT a, COUNT(*) FROM t",
        "SELECT * FROM t; SELECT * FROM t",
        "DELETE t",
    };
    for (size_t i = 0; i < sizeof wrong / sizeof wrong[0]; i++) {
        statement_t statement;
        error.text[0] = '\0';
        CHECK(!sql_parse(wrong[i], &statement, &error) && error.text[0] != '\0');
        sql_free(&statement);
    }
    pass("what is not in the subset of SQL is refused with a sentence");
}

// Pieces of statements in a random order: some are statements, and none may crash the reader.
static void test_random_texts(int times) {
    static const char *const pieces[] = {"SELECT", "*",
                                         "FROM",   "t",
                                         "WHERE",  "a",
                                         "=",      "<>",
                                         "'x''y'", "'",
                                         ";",      "--",
                                         "\n",     "(",
                                         ")",      ",",
                                         "INSERT", "INTO",
                                         "VALUES", "-",
                                         "12",     "-7",
                                         "AND",    "BETWEEN",
                                         "REPEAT", "CREATE",
                                         "TABLE",  "INDEX",
                                         "ON",     "TEXT",
                                         "COUNT",  "INTEGER",
                                         "DELETE", "\xff",
                                         "<",      ">=",
                                         "''",     "99999999999999999999999999"};
    int good = 0;
    for (int i = 0; i < times; i++) {
        char text[512] = "SELECT * FROM t ";
        int skeleton = random_below(4);
        if (skeleton == 0)
            strcpy(text, "INSERT INTO t VALUES (");
        else if (skeleton == 1)
            text[0] = '\0';
        for (int count = random_below(9); count > 0; count--) {
            strcat(text, pieces[random_below((int)(sizeof pieces / sizeof pieces[0]))]);
            if (random_below(5) != 0)
                strcat(text, " ");
        }
        statement_t statement;
        sql_statement_length(text);
        good += sql_parse(text, &statement, &error);
        sql_free(&statement);
    }
    CHECK(good > 0 && good < times / 2);
    pass("100,000 random mixtures of words and symbols are read without a crash");
}

int main(void) {
    test_ends();
    test_meaning();
    test_errors();
    test_random_texts(100000);
    return failures == 0 ? 0 : 1;
}
