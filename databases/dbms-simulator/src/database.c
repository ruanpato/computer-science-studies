// The folder of a database: opening, creating and closing the files of its tables.
#include "record.h"
#include "table_files.h"
#include <dirent.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

static char *path_of(const database_t *database, const char *name, const char *extension) {
    size_t size = strlen(database->folder) + strlen(name) + strlen(extension) + 2;
    char *path = malloc(size);
    if (path != NULL)
        snprintf(path, size, "%s/%s%s", database->folder, name, extension);
    return path;
}

static bool no_memory(const char *name, db_error_t *error) {
    return fail(error, "there is not enough memory to open the table %s", name);
}

static bool create_file(const database_t *database, const char *name, paged_file_t *file,
                        const char *extension, file_kind_t kind, uint32_t page_size, db_error_t *error) {
    char *path = path_of(database, name, extension);
    bool good = path == NULL ? no_memory(name, error)
                             : file_create(file, path, kind, page_size, database->cache, error);
    free(path);
    return good;
}

static bool open_file(const database_t *database, const char *name, paged_file_t *file, const char *extension,
                      file_kind_t kind, db_error_t *error) {
    char *path = path_of(database, name, extension);
    bool good = path == NULL ? no_memory(name, error) : file_open(file, path, kind, database->cache, error);
    free(path);
    return good;
}

static void remove_file(const database_t *database, const char *name, const char *extension) {
    char *path = path_of(database, name, extension);
    if (path != NULL)
        unlink(path);
    free(path);
}

bool index_create_file(const database_t *database, table_t *table, db_error_t *error) {
    index_remove_file(database, table);
    return create_file(database, table->name, &table->index, ".index", FILE_INDEX, table->rows.page_size,
                       error);
}

void index_remove_file(const database_t *database, table_t *table) {
    file_close(&table->index);
    remove_file(database, table->name, ".index");
}

// Small letters, digits and underscores, and no digit first. A name is also part of the name of a file.
static bool is_name(const char *name, size_t length) {
    if (length == 0 || length > LONGEST_NAME || (name[0] >= '0' && name[0] <= '9'))
        return false;
    for (size_t i = 0; i < length; i++)
        if (!((name[i] >= 'a' && name[i] <= 'z') || (name[i] >= '0' && name[i] <= '9') || name[i] == '_'))
            return false;
    return true;
}

// The columns are in the header of the file of rows.
static bool read_columns(table_t *table, db_error_t *error) {
    const uint8_t *header = table->rows.header, *end = header + table->rows.page_size;
    const uint8_t *next = header + HEADER_COLUMNS + 2;
    table->column_count = header[HEADER_COLUMNS];
    table->indexed_column = header[HEADER_COLUMNS + 1];
    if (table->column_count == 0 || table->column_count > MOST_COLUMNS)
        return damaged(&table->rows, 0, "it has an impossible number of columns", error);
    for (int i = 0; i < table->column_count; i++) {
        if (end - next < 2 || end - next - 2 < next[1] || !is_name((const char *)next + 2, next[1]) ||
            (next[0] != TYPE_INTEGER && next[0] != TYPE_TEXT))
            return damaged(&table->rows, 0, "it has an impossible column", error);
        table->columns[i] = (column_t){.type = (column_type_t)next[0]};
        memcpy(table->columns[i].name, next + 2, next[1]);
        next += 2 + next[1];
    }
    if (table->indexed_column != NO_INDEX && (table->indexed_column >= table->column_count ||
                                              table->columns[table->indexed_column].type != TYPE_INTEGER))
        return damaged(&table->rows, 0, "it has an index on an impossible column", error);
    return true;
}

bool table_write_columns(table_t *table, db_error_t *error) {
    uint8_t *header = table->rows.header, *next = header + HEADER_COLUMNS + 2;
    header[HEADER_COLUMNS] = (uint8_t)table->column_count;
    header[HEADER_COLUMNS + 1] = (uint8_t)table->indexed_column;
    for (int i = 0; i < table->column_count; i++) {
        size_t length = strlen(table->columns[i].name);
        if (next + 2 + length > header + table->rows.page_size)
            return fail(error,
                        "the names of the columns do not fit in the header, which is a page of %u bytes. Use "
                        "shorter names or larger pages.",
                        table->rows.page_size);
        next[0] = (uint8_t)table->columns[i].type;
        next[1] = (uint8_t)length;
        memcpy(next + 2, table->columns[i].name, length);
        next += 2 + length;
    }
    table->rows.header_changed = true;
    return true;
}

static void close_table(table_t *table) {
    file_close(&table->rows);
    file_close(&table->values);
    file_close(&table->index);
}

// Makes room for one more table, and returns it without adding it.
static table_t *new_table(database_t *database, const char *name, db_error_t *error) {
    table_t **tables = realloc(database->tables, (size_t)(database->table_count + 1) * sizeof *tables);
    if (tables != NULL)
        database->tables = tables;
    table_t *table = tables == NULL ? NULL : calloc(1, sizeof *table);
    if (table == NULL) {
        no_memory(name, error);
        return NULL;
    }
    snprintf(table->name, sizeof table->name, "%s", name);
    table->rows.descriptor = table->values.descriptor = table->index.descriptor = -1;
    table->indexed_column = NO_INDEX;
    return table;
}

// Keeps the tables in the order of their names.
static void add_table(database_t *database, table_t *table) {
    int position = database->table_count++;
    for (; position > 0 && strcmp(database->tables[position - 1]->name, table->name) > 0; position--)
        database->tables[position] = database->tables[position - 1];
    database->tables[position] = table;
}

static bool open_table(database_t *database, const char *name, db_error_t *error) {
    table_t *table = new_table(database, name, error);
    if (table == NULL)
        return false;
    db_error_t *problem = &table->problem;
    if (!open_file(database, name, &table->rows, ".table", FILE_ROWS, problem) ||
        !read_columns(table, problem) ||
        !open_file(database, name, &table->values, ".values", FILE_VALUES, problem) ||
        (table->indexed_column != NO_INDEX &&
         !open_file(database, name, &table->index, ".index", FILE_INDEX, problem)))
        close_table(table);
    add_table(database, table);
    return true;
}

static bool open_tables(database_t *database, DIR *directory, db_error_t *error) {
    for (struct dirent *entry; (entry = readdir(directory)) != NULL;) {
        size_t length = strcspn(entry->d_name, ".");
        char name[LONGEST_NAME + 1] = "";
        if (strcmp(entry->d_name + length, ".table") != 0 || !is_name(entry->d_name, length))
            continue;
        memcpy(name, entry->d_name, length);
        if (!open_table(database, name, error))
            return false;
    }
    return true;
}

bool database_open(database_t *database, const char *folder, uint32_t page_size, int cache_pages,
                   db_error_t *error) {
    *database = (database_t){.page_size = page_size};
    if (!is_page_size(page_size))
        return fail(error, "the page size has to be a power of two from %d to %d", SMALLEST_PAGE,
                    LARGEST_PAGE);
    if (!database_set_cache(database, cache_pages, error))
        return false;
    DIR *directory = NULL;
    bool good = true;
    if (mkdir(folder, 0777) != 0 && errno != EEXIST)
        good = fail(error, "cannot create the folder %s: %s", folder, strerror(errno));
    else if ((directory = opendir(folder)) == NULL)
        good = fail(error, "cannot open the folder %s: %s", folder, strerror(errno));
    else if ((database->folder = malloc(strlen(folder) + 1)) == NULL)
        good = fail(error, "there is not enough memory to open %s", folder);
    if (good) {
        strcpy(database->folder, folder);
        good = open_tables(database, directory, error);
    }
    if (directory != NULL)
        closedir(directory);
    if (!good)
        database_close(database);
    return good;
}

void database_close(database_t *database) {
    for (int i = 0; i < database->table_count; i++) {
        close_table(database->tables[i]);
        free(database->tables[i]);
    }
    free(database->tables);
    free(database->folder);
    cache_destroy(database->cache);
    *database = (database_t){0};
}

bool database_set_cache(database_t *database, int pages, db_error_t *error) {
    if (pages < SMALLEST_CACHE || pages > LARGEST_CACHE)
        return fail(error, "the cache can have from %d to %d pages", SMALLEST_CACHE, LARGEST_CACHE);
    page_cache_t *cache = cache_create(pages);
    if (cache == NULL)
        return fail(error, "there is not enough memory for a cache of %d pages", pages);
    cache_destroy(database->cache);
    database->cache = cache;
    for (int i = 0; i < database->table_count; i++) {
        table_t *table = database->tables[i];
        table->rows.cache = table->values.cache = table->index.cache = cache;
    }
    return true;
}

static table_t *find_table(const database_t *database, const char *name) {
    for (int i = 0; i < database->table_count; i++)
        if (strcmp(database->tables[i]->name, name) == 0)
            return database->tables[i];
    return NULL;
}

table_t *database_table(database_t *database, const char *name, db_error_t *error) {
    table_t *table = find_table(database, name);
    if (table == NULL) {
        fail(error, "there is no table %s", name);
        return NULL;
    }
    if (table->problem.text[0] != '\0') {
        *error = table->problem;
        return NULL;
    }
    return table;
}

int table_column(const table_t *table, const char *name, db_error_t *error) {
    for (int i = 0; i < table->column_count; i++)
        if (strcmp(table->columns[i].name, name) == 0)
            return i;
    fail(error, "the table %s has no column %s", table->name, name);
    return -1;
}

static bool check_names(const database_t *database, const char *name, const column_t *columns,
                        int column_count, db_error_t *error) {
    if (!is_name(name, strlen(name)))
        return fail(error, "%s cannot be the name of a table", name);
    if (find_table(database, name) != NULL)
        return fail(error, "there is already a table %s", name);
    if (column_count < 1 || column_count > MOST_COLUMNS)
        return fail(error, "a table has from 1 to %d columns", MOST_COLUMNS);
    for (int i = 0; i < column_count; i++) {
        if (!is_name(columns[i].name, strlen(columns[i].name)))
            return fail(error, "%s cannot be the name of a column", columns[i].name);
        for (int j = 0; j < i; j++)
            if (strcmp(columns[i].name, columns[j].name) == 0)
                return fail(error, "there are two columns %s", columns[i].name);
    }
    if (record_widest_size(columns, column_count) > rows_longest_record(database->page_size))
        return fail(error,
                    "a row of %s would not fit in a page of %u bytes. Use fewer columns or larger pages.",
                    name, database->page_size);
    return true;
}

bool table_create(database_t *database, const char *name, const column_t *columns, int column_count,
                  db_error_t *error) {
    if (!check_names(database, name, columns, column_count, error))
        return false;
    table_t *table = new_table(database, name, error);
    if (table == NULL)
        return false;
    table->column_count = column_count;
    memcpy(table->columns, columns, (size_t)column_count * sizeof *columns);
    uint32_t page_size = database->page_size;
    bool rows = create_file(database, name, &table->rows, ".table", FILE_ROWS, page_size, error);
    bool values =
        rows && create_file(database, name, &table->values, ".values", FILE_VALUES, page_size, error);
    if (values && table_write_columns(table, error) && file_flush(&table->values, error) &&
        file_flush(&table->rows, error)) {
        add_table(database, table);
        return true;
    }
    close_table(table);
    if (rows)
        remove_file(database, name, ".table");
    if (values)
        remove_file(database, name, ".values");
    free(table);
    return false;
}
