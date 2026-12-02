#include "sql.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef enum { TOKEN_WORD, TOKEN_NUMBER, TOKEN_TEXT, TOKEN_SYMBOL, TOKEN_END } token_kind_t;

// A token is a piece of the text of the statement; the one of a text has its apostrophes.
typedef struct {
    token_kind_t kind;
    const char *start;
    size_t length;
} token_t;

typedef struct {
    const char *text; // the whole statement, to count the lines
    token_t token;    // the next token, not used yet
    statement_t *statement;
    db_error_t *error;
} parser_t;

static bool is_letter(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_';
}

static bool is_digit(char c) {
    return c >= '0' && c <= '9';
}

static char small(char c) {
    return c >= 'A' && c <= 'Z' ? (char)(c - 'A' + 'a') : c;
}

static const char *skip_spaces_and_comments(const char *text) {
    for (;;) {
        text += strspn(text, " \t\r\n");
        if (text[0] != '-' || text[1] != '-')
            return text;
        text += strcspn(text, "\n");
    }
}

// Returns the length of a text with its apostrophes, or 0 when the last one is missing.
static size_t text_length(const char *start) {
    const char *end = start + 1;
    for (;;) {
        end += strcspn(end, "'");
        if (*end == '\0')
            return 0;
        if (end[1] != '\'')
            return (size_t)(end - start) + 1;
        end += 2;
    }
}

size_t sql_statement_length(const char *text) {
    const char *next = text;
    for (;;) {
        next = skip_spaces_and_comments(next);
        if (*next == '\0')
            return 0;
        if (*next == ';')
            return (size_t)(next - text) + 1;
        size_t length = *next == '\'' ? text_length(next) : 1;
        if (length == 0)
            return 0;
        next += length;
    }
}

bool sql_is_empty(const char *text) {
    return *skip_spaces_and_comments(text) == '\0';
}

static int line_of(const parser_t *parser) {
    int line = 1;
    for (const char *c = parser->text; c < parser->token.start; c++)
        line += *c == '\n';
    return line;
}

static bool expected(parser_t *parser, const char *what) {
    const token_t *token = &parser->token;
    if (token->kind == TOKEN_END)
        return fail(parser->error, "expected %s, and the statement ended", what);
    int length = token->length > 40 ? 40 : (int)token->length;
    return fail(parser->error, "line %d: expected %s, and found %.*s%s", line_of(parser), what, length,
                token->start, token->length > 40 ? "..." : "");
}

// Finds the next token after a place of the text.
static bool read_token(parser_t *parser, const char *from) {
    const char *start = skip_spaces_and_comments(from);
    token_t *token = &parser->token;
    *token = (token_t){TOKEN_SYMBOL, start, 1};
    if (*start == '\0' || *start == ';') {
        token->kind = TOKEN_END;
        if (*start == ';' && *skip_spaces_and_comments(start + 1) != '\0') {
            token->kind = TOKEN_SYMBOL;
            return expected(parser, "only one statement");
        }
    } else if (is_letter(*start)) {
        token->kind = TOKEN_WORD;
        while (is_letter(start[token->length]) || is_digit(start[token->length]))
            token->length++;
    } else if (is_digit(*start) || (*start == '-' && is_digit(start[1]))) {
        token->kind = TOKEN_NUMBER;
        while (is_digit(start[token->length]) || is_letter(start[token->length]) ||
               start[token->length] == '.')
            token->length++;
    } else if (*start == '\'') {
        token->kind = TOKEN_TEXT;
        token->length = text_length(start);
        if (token->length == 0)
            return fail(parser->error, "line %d: a text without its last apostrophe", line_of(parser));
    } else if ((*start == '<' && (start[1] == '=' || start[1] == '>')) ||
               (*start == '>' && start[1] == '=')) {
        token->length = 2;
    }
    return true;
}

static bool next_token(parser_t *parser) {
    return read_token(parser, parser->token.start + parser->token.length);
}

// The words of SQL are given here in capital letters.
static bool at(const parser_t *parser, const char *word) {
    const token_t *token = &parser->token;
    if ((token->kind != TOKEN_WORD && token->kind != TOKEN_SYMBOL) || strlen(word) != token->length)
        return false;
    for (size_t i = 0; i < token->length; i++)
        if (small(token->start[i]) != small(word[i]))
            return false;
    return true;
}

static bool take(parser_t *parser, const char *word) {
    return at(parser, word) ? next_token(parser) : expected(parser, word);
}

static bool take_name(parser_t *parser, const char *what, char *name) {
    const token_t *token = &parser->token;
    if (token->kind != TOKEN_WORD)
        return expected(parser, what);
    if (token->length > LONGEST_NAME)
        return fail(parser->error, "line %d: a name has at most %d characters", line_of(parser),
                    LONGEST_NAME);
    for (size_t i = 0; i < token->length; i++)
        name[i] = small(token->start[i]);
    name[token->length] = '\0';
    return next_token(parser);
}

static bool take_number(parser_t *parser, int64_t *number) {
    char digits[24];
    const token_t *token = &parser->token;
    char *end = digits;
    errno = 0;
    if (token->kind != TOKEN_NUMBER)
        return expected(parser, "a whole number");
    if (token->length < sizeof digits) {
        memcpy(digits, token->start, token->length);
        digits[token->length] = '\0';
        *number = strtoll(digits, &end, 10);
    }
    if (end == digits || *end != '\0' || errno != 0)
        return expected(parser, "a whole number that fits in 64 bits");
    return next_token(parser);
}

// Makes room for one more item at the end of an array.
static void *grow(parser_t *parser, void *items, int count, size_t size) {
    if ((count & (count - 1)) != 0)
        return items; // the room doubles each time that the count is a power of two
    void *more = realloc(items, (count == 0 ? 1 : 2 * (size_t)count) * size);
    if (more == NULL)
        fail(parser->error, "there is not enough memory for the statement");
    return more;
}

// Takes a text of the statement, and gives it times times in a row.
static bool add_text(parser_t *parser, const token_t *token, int64_t times, value_t *value) {
    statement_t *statement = parser->statement;
    char **texts = grow(parser, statement->texts, statement->text_count, sizeof *texts);
    if (texts == NULL)
        return false;
    statement->texts = texts;
    size_t length = 0;
    for (size_t i = 1; i + 1 < token->length; i++, length++)
        i += token->start[i] == '\'';
    if (times < 0 || (length > 0 && (uint64_t)times > LONGEST_TEXT / length))
        return fail(parser->error, "line %d: a text has from 0 to %u bytes", line_of(parser), LONGEST_TEXT);
    size_t total = length * (size_t)times;
    char *text = malloc(total + 1), *end = text;
    if (text == NULL)
        return fail(parser->error, "there is not enough memory for a text of %zu bytes", total);
    statement->texts[statement->text_count++] = text;
    for (int64_t copy = 0; copy < times && length > 0; copy++)
        for (size_t i = 1; i + 1 < token->length; i++) {
            i += token->start[i] == '\'';
            *end++ = token->start[i];
        }
    *value = (value_t){.type = TYPE_TEXT, .text = text, .length = (uint32_t)total};
    return true;
}

static bool take_value(parser_t *parser, value_t *value) {
    token_t text = parser->token;
    int64_t times = 1;
    if (parser->token.kind == TOKEN_NUMBER) {
        *value = (value_t){.type = TYPE_INTEGER, .text = ""};
        return take_number(parser, &value->integer);
    }
    if (parser->token.kind == TOKEN_TEXT)
        return add_text(parser, &text, 1, value) && next_token(parser);
    if (!at(parser, "REPEAT"))
        return expected(parser, "a value");
    if (!next_token(parser) || !take(parser, "("))
        return false;
    text = parser->token;
    if (text.kind != TOKEN_TEXT)
        return expected(parser, "a text");
    return next_token(parser) && take(parser, ",") && take_number(parser, &times) && take(parser, ")") &&
           add_text(parser, &text, times, value);
}

static bool add_condition(parser_t *parser, const char *column, comparison_t comparison, value_t value) {
    statement_t *statement = parser->statement;
    named_condition_t *conditions =
        grow(parser, statement->conditions, statement->condition_count, sizeof *conditions);
    if (conditions == NULL)
        return false;
    statement->conditions = conditions;
    named_condition_t *condition = &conditions[statement->condition_count++];
    *condition = (named_condition_t){.comparison = comparison, .value = value};
    strcpy(condition->column, column);
    return true;
}

static bool take_condition(parser_t *parser) {
    static const struct {
        const char *symbol;
        comparison_t comparison;
    } comparisons[] = {{"=", EQUAL},          {"<>", NOT_EQUAL}, {"<", LESS},
                       {"<=", LESS_OR_EQUAL}, {">", GREATER},    {">=", GREATER_OR_EQUAL}};
    char column[LONGEST_NAME + 1];
    value_t first, last;
    if (!take_name(parser, "the name of a column", column))
        return false;
    if (at(parser, "BETWEEN"))
        return next_token(parser) && take_value(parser, &first) && take(parser, "AND") &&
               take_value(parser, &last) && add_condition(parser, column, GREATER_OR_EQUAL, first) &&
               add_condition(parser, column, LESS_OR_EQUAL, last);
    for (size_t i = 0; i < sizeof comparisons / sizeof comparisons[0]; i++)
        if (at(parser, comparisons[i].symbol))
            return next_token(parser) && take_value(parser, &first) &&
                   add_condition(parser, column, comparisons[i].comparison, first);
    return expected(parser, "=, <>, <, <=, >, >= or BETWEEN");
}

static bool take_conditions(parser_t *parser) {
    if (!at(parser, "WHERE"))
        return true;
    do {
        if (!next_token(parser) || !take_condition(parser))
            return false;
    } while (at(parser, "AND"));
    return true;
}

static bool parse_create_table(parser_t *parser) {
    statement_t *statement = parser->statement;
    if (!take_name(parser, "the name of a table", statement->table) || !take(parser, "("))
        return false;
    for (;;) {
        if (statement->column_count == MOST_COLUMNS)
            return fail(parser->error, "a table has at most %d columns", MOST_COLUMNS);
        column_t *column = &statement->columns[statement->column_count++];
        if (!take_name(parser, "the name of a column", column->name))
            return false;
        if (!at(parser, "INTEGER") && !at(parser, "TEXT"))
            return expected(parser, "INTEGER or TEXT");
        column->type = at(parser, "INTEGER") ? TYPE_INTEGER : TYPE_TEXT;
        if (!next_token(parser))
            return false;
        if (!at(parser, ","))
            return at(parser, ")") ? next_token(parser) : expected(parser, "a comma or )");
        if (!next_token(parser))
            return false;
    }
}

static bool parse_create(parser_t *parser) {
    statement_t *statement = parser->statement;
    if (at(parser, "TABLE"))
        return next_token(parser) && parse_create_table(parser);
    if (!at(parser, "INDEX"))
        return expected(parser, "TABLE or INDEX");
    statement->kind = STATEMENT_CREATE_INDEX;
    statement->column_count = 1;
    return next_token(parser) && take(parser, "ON") &&
           take_name(parser, "the name of a table", statement->table) && take(parser, "(") &&
           take_name(parser, "the name of a column", statement->columns[0].name) && take(parser, ")");
}

static bool take_row(parser_t *parser) {
    statement_t *statement = parser->statement;
    int first = statement->value_count;
    if (!take(parser, "("))
        return false;
    for (;;) {
        value_t *values = grow(parser, statement->values, statement->value_count, sizeof *values);
        if (values == NULL)
            return false;
        statement->values = values;
        if (!take_value(parser, &values[statement->value_count]))
            return false;
        statement->value_count++;
        if (!at(parser, ","))
            break;
        if (!next_token(parser))
            return false;
    }
    if (!at(parser, ")"))
        return expected(parser, "a comma or )");
    int row = ++statement->row_count, count = statement->value_count - first;
    if (count * row != statement->value_count)
        return fail(parser->error, "row %d has %d values, and the rows before it have %d", row, count,
                    first / (row - 1));
    return next_token(parser);
}

static bool parse_insert(parser_t *parser) {
    if (!take(parser, "INTO") || !take_name(parser, "the name of a table", parser->statement->table) ||
        !take(parser, "VALUES") || !take_row(parser))
        return false;
    while (at(parser, ","))
        if (!next_token(parser) || !take_row(parser))
            return false;
    return true;
}

static bool take_selected_columns(parser_t *parser) {
    statement_t *statement = parser->statement;
    if (at(parser, "*"))
        return next_token(parser);
    for (;;) {
        if (statement->column_count == MOST_COLUMNS)
            return fail(parser->error, "a SELECT has at most %d columns", MOST_COLUMNS);
        char *name = statement->columns[statement->column_count].name;
        if (!take_name(parser, "*, COUNT(*) or the name of a column", name))
            return false;
        if (statement->column_count == 0 && strcmp(name, "count") == 0 && at(parser, "(")) {
            statement->counts_rows = true;
            return next_token(parser) && take(parser, "*") && take(parser, ")");
        }
        statement->column_count++;
        if (!at(parser, ","))
            return true;
        if (!next_token(parser))
            return false;
    }
}

static bool parse_select(parser_t *parser) {
    return take_selected_columns(parser) && take(parser, "FROM") &&
           take_name(parser, "the name of a table", parser->statement->table) && take_conditions(parser);
}

static bool parse_delete(parser_t *parser) {
    return take(parser, "FROM") && take_name(parser, "the name of a table", parser->statement->table) &&
           take_conditions(parser);
}

bool sql_parse(const char *text, statement_t *statement, db_error_t *error) {
    static const struct {
        const char *word;
        statement_kind_t kind;
        bool (*parse)(parser_t *parser);
    } statements[] = {{"CREATE", STATEMENT_CREATE_TABLE, parse_create},
                      {"INSERT", STATEMENT_INSERT, parse_insert},
                      {"SELECT", STATEMENT_SELECT, parse_select},
                      {"DELETE", STATEMENT_DELETE, parse_delete}};
    parser_t parser = {.text = text, .statement = statement, .error = error};
    *statement = (statement_t){0};
    if (!read_token(&parser, text))
        return false;
    for (size_t i = 0; i < sizeof statements / sizeof statements[0]; i++) {
        if (!at(&parser, statements[i].word))
            continue;
        statement->kind = statements[i].kind;
        if (!next_token(&parser) || !statements[i].parse(&parser))
            return false;
        return parser.token.kind == TOKEN_END ? true : expected(&parser, "the end of the statement");
    }
    return expected(&parser, "CREATE, INSERT, SELECT or DELETE");
}

void sql_free(statement_t *statement) {
    for (int i = 0; i < statement->text_count; i++)
        free(statement->texts[i]);
    free(statement->texts);
    free(statement->values);
    free(statement->conditions);
    *statement = (statement_t){0};
}
