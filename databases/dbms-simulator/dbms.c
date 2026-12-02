// The program: it reads statements of SQL and commands that start with a dot, runs them on the tables of a
// folder and says how many pages each one read.
#include "src/output.h"
#include "src/sql.h"
#include <errno.h>
#include <inttypes.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define DEFAULT_FOLDER "build/database"

typedef struct {
    database_t database;
    path_t path;
    int width; // characters of a value that are shown, or 0 for all
    bool quit;
} shell_t;

static void print_help(void) {
    printf("Statements, which end with a semicolon:\n"
           "  CREATE TABLE table (column INTEGER, column TEXT);\n"
           "  INSERT INTO table VALUES (1, 'it''s a text'), (2, REPEAT('ha', 5000));\n"
           "  SELECT * FROM table WHERE column >= 3 AND column <> 5;\n"
           "  SELECT column, column FROM table WHERE column BETWEEN 3 AND 8;\n"
           "  SELECT COUNT(*) FROM table;\n"
           "  DELETE FROM table WHERE column = 'a text';\n"
           "  CREATE INDEX ON table (column);\n"
           "Commands, one on each line:\n"
           "  .tables                  the tables, their columns and their pages\n"
           "  .page table 1            draw a page of the rows; table.values and table.index work too\n"
           "  .tree table              draw the index, level by level\n"
           "  .check [table]           read every page and check the rules\n"
           "  .compare SELECT ...;     run a SELECT with the index and without it\n"
           "  .index on|off            let the statements use the index, or not\n"
           "  .cache 16                how many pages the cache keeps during a statement\n"
           "  .width 40                how many characters of a value are shown, 0 for all\n"
           "  .help, .quit\n");
}

static void print_usage(void) {
    printf("usage: dbms [options] [folder]\n\n"
           "Opens the tables of a folder, which is created when it does not exist (%s without one), and\n"
           "reads statements and commands from the terminal or from a file.\n\n"
           "  --page-size N   bytes in a page of the tables that are created: a power of two from %d to %d\n"
           "                  (%d without it)\n"
           "  --cache N       pages that the cache keeps during a statement, from %d to %d (%d without it)\n"
           "  --no-color      no colours; the NO_COLOR variable does the same\n"
           "  --help          this text\n\n",
           DEFAULT_FOLDER, SMALLEST_PAGE, LARGEST_PAGE, DEFAULT_PAGE, SMALLEST_CACHE, LARGEST_CACHE,
           DEFAULT_CACHE);
    print_help();
}

// SELECT

typedef struct {
    const int *columns; // the ones to show
    int width;
    grid_t grid;
} showing_t;

static bool show_row(const value_t *row, void *context, db_error_t *error) {
    showing_t *showing = context;
    for (int i = 0; i < showing->grid.column_count; i++) {
        char *cell = show_value(&row[showing->columns[i]], showing->width);
        bool good = cell != NULL && grid_add(&showing->grid, cell);
        free(cell);
        if (!good)
            return fail(error, "there is not enough memory to show the rows");
    }
    return true;
}

static bool count_row(const value_t *row, void *context, db_error_t *error) {
    (void)row;
    (void)error;
    ++*(int64_t *)context;
    return true;
}

// The columns and the conditions of a statement, as positions in a table.
typedef struct {
    table_t *table;
    int columns[MOST_COLUMNS];
    int column_count;
    bool wanted[MOST_COLUMNS];
    condition_t *conditions;
} plan_t;

static bool make_plan(shell_t *shell, const statement_t *statement, plan_t *plan, db_error_t *error) {
    *plan = (plan_t){.table = database_table(&shell->database, statement->table, error)};
    if (plan->table == NULL)
        return false;
    bool all = statement->kind == STATEMENT_SELECT && statement->column_count == 0 && !statement->counts_rows;
    plan->column_count = all ? plan->table->column_count : statement->column_count;
    for (int i = 0; i < plan->column_count; i++) {
        plan->columns[i] = all ? i : table_column(plan->table, statement->columns[i].name, error);
        if (plan->columns[i] < 0)
            return false;
        plan->wanted[plan->columns[i]] = true;
    }
    plan->conditions = malloc((size_t)(statement->condition_count + 1) * sizeof *plan->conditions);
    if (plan->conditions == NULL)
        return fail(error, "there is not enough memory for the conditions");
    for (int i = 0; i < statement->condition_count; i++) {
        const named_condition_t *condition = &statement->conditions[i];
        int column = table_column(plan->table, condition->column, error);
        if (column < 0)
            return false;
        if (plan->table->columns[column].type != condition->value.type)
            return fail(error, "the column %s is %s, and is compared with another type", condition->column,
                        condition->value.type == TYPE_TEXT ? "an INTEGER" : "a TEXT");
        plan->conditions[i] = (condition_t){column, condition->comparison, condition->value};
    }
    return true;
}

static bool run_select(shell_t *shell, const statement_t *statement, const plan_t *plan, db_error_t *error) {
    const char *titles[MOST_COLUMNS] = {"count"};
    bool to_the_right[MOST_COLUMNS] = {true};
    int64_t count = 0;
    cost_t cost;
    showing_t showing = {plan->columns, shell->width, {.titles = titles, .to_the_right = to_the_right}};
    showing.grid.column_count = statement->counts_rows ? 1 : plan->column_count;
    for (int i = 0; i < plan->column_count; i++) {
        titles[i] = plan->table->columns[plan->columns[i]].name;
        to_the_right[i] = plan->table->columns[plan->columns[i]].type == TYPE_INTEGER;
    }
    bool good = table_select(&shell->database, plan->table, plan->conditions, statement->condition_count,
                             plan->wanted, shell->path, statement->counts_rows ? count_row : show_row,
                             statement->counts_rows ? (void *)&count : &showing, &cost, error);
    if (good && statement->counts_rows && !grid_add_number(&showing.grid, count))
        good = fail(error, "there is not enough memory to show the rows");
    if (!good) {
        grid_free(&showing.grid);
        return false;
    }
    grid_print(&showing.grid);
    print_cost(plan->table, &cost, "found");
    return true;
}

// Adds up a number for each row, so that the same rows in another order have the same total.
static bool add_row(const value_t *row, void *context, db_error_t *error) {
    const plan_t *plan = ((void **)context)[0];
    uint64_t *total = ((void **)context)[1];
    uint32_t mixed = 0;
    (void)error;
    for (int i = 0; i < plan->column_count; i++) {
        const value_t *value = &row[plan->columns[i]];
        uint32_t number = value->type == TYPE_INTEGER
                              ? crc32_of((const uint8_t *)&value->integer, sizeof value->integer)
                              : crc32_of((const uint8_t *)value->text, value->length);
        mixed = mixed * 31 + number + 1;
    }
    *total += (uint64_t)mixed + 1;
    return true;
}

static bool compare_paths(shell_t *shell, const statement_t *statement, db_error_t *error) {
    static const char *const titles[] = {"",      "rows",   "pages read",  "index",
                                         "table", "values", "in the cache"};
    static const bool to_the_right[] = {false, true, true, true, true, true, true};
    static const char *const names[] = {"with the index", "without it"};
    grid_t grid = {.column_count = 7, .titles = titles, .to_the_right = to_the_right};
    uint64_t totals[2] = {0, 0};
    cost_t costs[2];
    plan_t plan;
    bool good = statement->kind == STATEMENT_SELECT ? make_plan(shell, statement, &plan, error)
                                                    : fail(error, "only a SELECT can be compared");
    for (int i = 0; i < 2 && good; i++) {
        void *context[] = {&plan, &totals[i]};
        good = table_select(&shell->database, plan.table, plan.conditions, statement->condition_count,
                            plan.wanted, i == 0 ? PATH_INDEX_IF_USEFUL : PATH_FULL_SCAN, add_row, context,
                            &costs[i], error);
        if (good && i == 0 && !costs[0].used_index)
            good =
                fail(error, "the index cannot answer this: %s",
                     plan.table->indexed_column == NO_INDEX ? "the table has none"
                                                            : "no condition is about a range of its column");
        if (!good)
            break;
        uint64_t requests = costs[i].index.requests + costs[i].table.requests + costs[i].values.requests;
        uint64_t numbers[] = {costs[i].rows,        pages_read(&costs[i]), costs[i].index.reads,
                              costs[i].table.reads, costs[i].values.reads, requests - pages_read(&costs[i])};
        good = grid_add(&grid, names[i]);
        for (int j = 0; j < 6 && good; j++)
            good = grid_add_number(&grid, (int64_t)numbers[j]);
        if (!good)
            fail(error, "there is not enough memory to compare");
    }
    if (statement->kind == STATEMENT_SELECT)
        free(plan.conditions);
    if (good && (costs[0].rows != costs[1].rows || totals[0] != totals[1]))
        good = fail(error, "the two ways found different rows. Check the table %s.", plan.table->name);
    if (!good) {
        grid_free(&grid);
        return false;
    }
    grid_print(&grid);
    uint64_t with = pages_read(&costs[0]), without = pages_read(&costs[1]);
    if (with <= without)
        printf("The same rows. The index read %.1f%% of the pages of the full scan.\n",
               without == 0 ? 100.0 : 100.0 * (double)with / (double)without);
    else
        printf("The same rows. Here the full scan is better: the index read %.1f times its pages.\n",
               (double)with / (double)without);
    return true;
}

// The other statements

static bool run_insert(shell_t *shell, const statement_t *statement, db_error_t *error) {
    table_t *table = database_table(&shell->database, statement->table, error);
    cost_t cost;
    if (table == NULL)
        return false;
    int given = statement->value_count / statement->row_count;
    if (given != table->column_count)
        return fail(error, "the table %s has %d columns, and the number of values in a row is %d",
                    table->name, table->column_count, given);
    if (!table_insert(&shell->database, table, statement->values, statement->row_count, &cost, error))
        return false;
    print_cost(table, &cost, "inserted");
    return true;
}

static bool run_create_index(shell_t *shell, const statement_t *statement, const plan_t *plan,
                             db_error_t *error) {
    cost_t cost;
    (void)statement;
    if (!table_create_index(&shell->database, plan->table, plan->columns[0], &cost, error))
        return false;
    print_cost(plan->table, &cost, "in the index");
    return true;
}

static bool run_delete(shell_t *shell, const statement_t *statement, const plan_t *plan, db_error_t *error) {
    cost_t cost;
    if (!table_delete(&shell->database, plan->table, plan->conditions, statement->condition_count,
                      shell->path, &cost, error))
        return false;
    print_cost(plan->table, &cost, "deleted");
    return true;
}

static bool run_statement(shell_t *shell, const statement_t *statement, db_error_t *error) {
    if (statement->kind == STATEMENT_INSERT)
        return run_insert(shell, statement, error);
    if (statement->kind == STATEMENT_CREATE_TABLE) {
        if (!table_create(&shell->database, statement->table, statement->columns, statement->column_count,
                          error))
            return false;
        printf("Table %s created, with pages of %u bytes.\n", statement->table, shell->database.page_size);
        return true;
    }
    plan_t plan;
    bool good = make_plan(shell, statement, &plan, error);
    if (good && statement->kind == STATEMENT_SELECT)
        good = run_select(shell, statement, &plan, error);
    else if (good && statement->kind == STATEMENT_DELETE)
        good = run_delete(shell, statement, &plan, error);
    else if (good)
        good = run_create_index(shell, statement, &plan, error);
    free(plan.conditions);
    return good;
}

static bool run_sql(shell_t *shell, const char *text, bool compare, db_error_t *error) {
    statement_t statement;
    bool good = sql_parse(text, &statement, error);
    if (good)
        good = compare ? compare_paths(shell, &statement, error) : run_statement(shell, &statement, error);
    sql_free(&statement);
    return good;
}

// Commands

static char *next_word(char **text) {
    char *word = *text + strspn(*text, " \t");
    char *end = word + strcspn(word, " \t");
    *text = end + strspn(end, " \t");
    *end = '\0';
    return word;
}

static bool parse_number(const char *word, int *number) {
    char *end;
    errno = 0;
    long value = strtol(word, &end, 10);
    if (end == word || *end != '\0' || errno != 0 || value < 0 || value > 1000000000)
        return false;
    *number = (int)value;
    return true;
}

static bool list_tables(shell_t *shell) {
    if (shell->database.table_count == 0)
        printf("There are no tables in %s yet.\n", shell->database.folder);
    for (int i = 0; i < shell->database.table_count; i++) {
        const table_t *table = shell->database.tables[i];
        printf("%s%s%s", color_on(CYAN), table->name, color_off());
        if (table->problem.text[0] != '\0') {
            printf(": %s%s%s\n", color_on(RED), table->problem.text, color_off());
            continue;
        }
        for (int j = 0; j < table->column_count; j++)
            printf("%s%s %s%s", j == 0 ? " (" : ", ", table->columns[j].name,
                   table->columns[j].type == TYPE_INTEGER ? "INTEGER" : "TEXT",
                   j == table->indexed_column ? " indexed" : "");
        printf(")\n  rows: %" PRIu64 ", in pages: %u; long values: %" PRIu64 ", in pages: %u",
               table->rows.items, table->rows.page_count - 1, table->values.items,
               table->values.page_count - 1);
        if (table->indexed_column != NO_INDEX)
            printf("; pages of the index: %u", table->index.page_count - 1);
        printf("; bytes in a page: %u", table->rows.page_size);
        printf("\n");
    }
    return true;
}

static bool check_tables(shell_t *shell, const char *name, db_error_t *error) {
    bool all = *name == '\0';
    if (!all && database_table(&shell->database, name, error) == NULL)
        return false;
    int problems = 0;
    for (int i = 0; i < shell->database.table_count; i++) {
        table_t *table = shell->database.tables[i];
        cost_t cost;
        if (!all && strcmp(table->name, name) != 0)
            continue;
        db_error_t problem = table->problem;
        if (problem.text[0] == '\0' && table_check(&shell->database, table, &cost, &problem)) {
            printf("%s%s is right%s. Rows: %" PRIu64 ", pages read: %" PRIu64 ".\n", color_on(GREEN),
                   table->name, color_off(), cost.rows, pages_read(&cost));
            continue;
        }
        printf("%s%s has a problem%s: %s\n", color_on(RED), table->name, color_off(), problem.text);
        problems++;
    }
    return problems == 0 ||
           fail(error, "the check failed for %d %s", problems, problems == 1 ? "table" : "tables");
}

static bool command_page(shell_t *shell, char *name, const char *number_word, db_error_t *error) {
    char *dot = strchr(name, '.');
    const char *kind_name = "table";
    if (dot != NULL) {
        *dot = '\0';
        kind_name = dot + 1;
    }
    int number;
    file_kind_t kind = strcmp(kind_name, "values") == 0  ? FILE_VALUES
                       : strcmp(kind_name, "index") == 0 ? FILE_INDEX
                                                         : FILE_ROWS;
    if (*name == '\0' || !parse_number(number_word, &number) ||
        (kind == FILE_ROWS && strcmp(kind_name, "table") != 0))
        return fail(error, "use .page table 1, .page table.values 1 or .page table.index 1");
    table_t *table = database_table(&shell->database, name, error);
    return table != NULL && draw_page(&shell->database, table, kind, (uint32_t)number, error);
}

static bool command_tree(shell_t *shell, const char *name, db_error_t *error) {
    table_t *table = database_table(&shell->database, name, error);
    if (table == NULL)
        return false;
    cache_empty(shell->database.cache);
    return draw_tree(table, error);
}

static bool command_index(shell_t *shell, const char *word, db_error_t *error) {
    if (strcmp(word, "on") != 0 && strcmp(word, "off") != 0)
        return fail(error, "use .index on or .index off");
    shell->path = strcmp(word, "on") == 0 ? PATH_INDEX_IF_USEFUL : PATH_FULL_SCAN;
    printf("The statements %s.\n",
           shell->path == PATH_FULL_SCAN ? "read the whole table" : "use the index when they can");
    return true;
}

static bool run_command(shell_t *shell, char *line, db_error_t *error) {
    char *command = next_word(&line);
    int number = 0;
    if (strcmp(command, ".compare") == 0)
        return run_sql(shell, line, true, error);
    char *first = next_word(&line), *second = next_word(&line);
    if (strcmp(command, ".help") == 0)
        print_help();
    else if (strcmp(command, ".quit") == 0 || strcmp(command, ".exit") == 0)
        shell->quit = true;
    else if (strcmp(command, ".tables") == 0)
        return list_tables(shell);
    else if (strcmp(command, ".page") == 0)
        return command_page(shell, first, second, error);
    else if (strcmp(command, ".tree") == 0)
        return command_tree(shell, first, error);
    else if (strcmp(command, ".check") == 0)
        return check_tables(shell, first, error);
    else if (strcmp(command, ".index") == 0)
        return command_index(shell, first, error);
    else if (strcmp(command, ".cache") == 0) {
        if (!parse_number(first, &number))
            return fail(error, "use .cache with a number of pages, as in .cache 16");
        if (!database_set_cache(&shell->database, number, error))
            return false;
        printf("The cache keeps up to %d %s during a statement.\n", number, number == 1 ? "page" : "pages");
    } else if (strcmp(command, ".width") == 0) {
        if (!parse_number(first, &number))
            return fail(error, "use .width with a number of characters, as in .width 40");
        shell->width = number;
    } else
        return fail(error, "there is no command %s. Try .help.", command);
    return true;
}

// Reading

typedef struct {
    char *text; // what was read and is not a whole statement yet
    size_t length, room;
} pending_t;

static bool add_line(pending_t *pending, const char *line) {
    size_t length = strlen(line);
    if (pending->length + length + 2 > pending->room) {
        size_t room = 2 * pending->room + length + 2;
        char *text = realloc(pending->text, room);
        if (text == NULL)
            return false;
        pending->text = text;
        pending->room = room;
    }
    memcpy(pending->text + pending->length, line, length);
    pending->length += length;
    pending->text[pending->length++] = '\n';
    pending->text[pending->length] = '\0';
    return true;
}

static void drop_start(pending_t *pending, size_t length) {
    pending->length -= length;
    memmove(pending->text, pending->text + length, pending->length + 1);
}

static bool report(bool good, const db_error_t *error) {
    if (!good)
        printf("%serror:%s %s\n", color_on(RED), color_off(), error->text);
    return good;
}

// Runs the statements that are complete. Returns false when one of them failed.
static bool run_pending(shell_t *shell, pending_t *pending) {
    db_error_t error = {""};
    bool good = true;
    for (size_t length; (length = sql_statement_length(pending->text)) > 0;) {
        char after = pending->text[length];
        pending->text[length] = '\0';
        good = report(run_sql(shell, pending->text, false, &error), &error) && good;
        pending->text[length] = after;
        drop_start(pending, length);
    }
    if (sql_is_empty(pending->text))
        drop_start(pending, pending->length);
    return good;
}

// Returns the exit status: 1 when a statement or a command that came from a file failed.
static int run_shell(shell_t *shell) {
    bool terminal = isatty(STDIN_FILENO), good = true;
    pending_t pending = {0};
    char *line = NULL;
    size_t room = 0;
    db_error_t error = {""};
    if (!add_line(&pending, ""))
        return 1;
    drop_start(&pending, pending.length);
    if (terminal)
        printf("The tables are in %s. Type .help for help and .quit to leave.\n", shell->database.folder);
    while (!shell->quit) {
        printf("%s%s%s ", color_on(GREEN), pending.length == 0 ? "dbms>" : "  ...", color_off());
        fflush(stdout);
        if (getline(&line, &room, stdin) < 0)
            break;
        line[strcspn(line, "\r\n")] = '\0';
        if (!terminal)
            printf("%s\n", line);
        if (pending.length == 0 && line[strspn(line, " \t")] == '.') {
            good = report(run_command(shell, line, &error), &error) && good;
        } else if (!add_line(&pending, line)) {
            fprintf(stderr, "dbms: there is not enough memory for the statement\n");
            good = false;
            break;
        } else {
            good = run_pending(shell, &pending) && good;
        }
    }
    if (!shell->quit)
        printf("\n");
    if (pending.length > 0 && sql_statement_length(pending.text) == 0 && !shell->quit) {
        fail(&error, "the last statement has no semicolon, or a text without its last apostrophe");
        good = report(false, &error);
    }
    free(pending.text);
    free(line);
    return good || terminal ? 0 : 1;
}

static bool usage_error(const char *message, const char *argument) {
    fprintf(stderr, "dbms: %s%s. Try --help.\n", message, argument);
    return false;
}

typedef struct {
    const char *folder;
    int page_size, cache;
    bool colors, help;
} options_t;

static bool read_options(int argc, char **argv, options_t *options) {
    for (int i = 1; i < argc; i++) {
        bool page_size = strcmp(argv[i], "--page-size") == 0, cache = strcmp(argv[i], "--cache") == 0;
        if (page_size || cache) {
            if (i + 1 == argc ||
                !parse_number(argv[i + 1], page_size ? &options->page_size : &options->cache))
                return usage_error("a number is missing after ", argv[i]);
            i++;
        } else if (strcmp(argv[i], "--no-color") == 0)
            options->colors = false;
        else if (strcmp(argv[i], "--help") == 0)
            options->help = true;
        else if (argv[i][0] == '-')
            return usage_error("unknown option ", argv[i]);
        else if (options->folder != NULL)
            return usage_error("only one folder can be open, and there is another one: ", argv[i]);
        else
            options->folder = argv[i];
    }
    return true;
}

int main(int argc, char **argv) {
    options_t options = {NULL, DEFAULT_PAGE, DEFAULT_CACHE, true, false};
    if (!read_options(argc, argv, &options))
        return 2;
    if (options.help) {
        print_usage();
        return 0;
    }
    output_start(options.colors);
    shell_t shell = {.path = PATH_INDEX_IF_USEFUL, .width = 40};
    db_error_t error;
    if (!database_open(&shell.database, options.folder == NULL ? DEFAULT_FOLDER : options.folder,
                       (uint32_t)options.page_size, options.cache, &error)) {
        fprintf(stderr, "dbms: %s\n", error.text);
        return 1;
    }
    int status = run_shell(&shell);
    database_close(&shell.database);
    return status;
}
