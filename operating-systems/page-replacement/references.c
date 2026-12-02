#include "references.h"
#include "../cpu-scheduling/seeded_random.h"
#include "../cpu-scheduling/support.h"
#include <errno.h>
#include <limits.h>
#include <stdlib.h>
#include <string.h>
#define LINE_SIZE 256
#define TOKEN_SIZE 32
#define SEPARATORS " \t\r\n"
#define MAXIMUM_ADDRESS 0xFFFFFFFFUL // the traces come from 32-bit programs
#define MAXIMUM_ACCESS 4096          // bytes of one access

struct reader {
    const char *file_name;
    int line;
    char *error;
    size_t error_size;
};

static bool fail(const struct reader *reader, const char *problem, const char *detail) {
    snprintf(reader->error, reader->error_size, "%s:%d: %s%s%s", reader->file_name, reader->line, problem,
             detail != NULL ? ": " : "", detail != NULL ? detail : "");
    return false;
}

// ---------------------------------------------------------------- the array of references

static bool add_reference(struct reference_string *string, int page) {
    int count = string->count;
    if (count == MAXIMUM_REFERENCES)
        return false;
    if ((count & (count - 1)) == 0) // the array doubles at every power of two, which is when it is full
        string->pages = resize_array(string->pages, count > 0 ? 2 * (size_t)count : 1, sizeof page);
    string->pages[string->count++] = page;
    return true;
}

static int compare_pages(const void *a, const void *b) {
    int left = *(const int *)a, right = *(const int *)b;
    return (left > right) - (left < right);
}

// Gives each page its place among the different pages in increasing order.
static void number_pages(struct reference_string *string) {
    size_t count = (size_t)string->count;
    int *sorted = resize_array(NULL, count, sizeof *sorted), distinct = 0;
    memcpy(sorted, string->pages, count * sizeof *sorted);
    qsort(sorted, count, sizeof *sorted, compare_pages);
    for (size_t i = 0; i < count; i++)
        if (i == 0 || sorted[i] != sorted[distinct - 1])
            sorted[distinct++] = sorted[i];
    string->distinct = distinct;
    string->indexes = resize_array(NULL, count, sizeof *string->indexes);
    for (size_t i = 0; i < count; i++) {
        const int *found =
            bsearch(&string->pages[i], sorted, (size_t)distinct, sizeof *sorted, compare_pages);
        string->indexes[i] = (int)(found - sorted);
    }
    free(sorted);
}

static bool finish_reading(struct reader *reader, FILE *file, bool read, struct reference_string *string) {
    if (read && ferror(file))
        read = fail(reader, "the file could not be read to its end", NULL);
    if (read && string->count == 0)
        read = fail(reader, "no reference", NULL);
    if (read)
        number_pages(string);
    else
        free_references(string);
    return read;
}

static bool is_too_long(const struct reader *reader) {
    char limit[TOKEN_SIZE];
    snprintf(limit, sizeof limit, "%d", MAXIMUM_REFERENCES);
    return fail(reader, "more references than the limit", limit);
}

// ---------------------------------------------------------------- page numbers

// Skips blanks and comments and reads up to the next blank. Returns false at the end of the file.
static bool read_token(FILE *file, struct reader *reader, char *token) {
    int c = getc(file), length = 0;
    for (; c != EOF && (c == '#' || strchr(SEPARATORS, c) != NULL); c = getc(file)) {
        if (c == '#')
            while (c != EOF && c != '\n')
                c = getc(file);
        reader->line += c == '\n';
    }
    for (; c != EOF && c != '#' && strchr(SEPARATORS, c) == NULL; c = getc(file))
        if (length < TOKEN_SIZE - 1) // a longer one is cut, and it is no number anyway
            token[length++] = (char)c;
    token[length] = '\0';
    ungetc(c, file); // a line end is counted in the next call; nothing happens at the end of the file
    return length > 0;
}

static bool read_all_pages(FILE *file, struct reader *reader, struct reference_string *string) {
    char token[TOKEN_SIZE], problem[96];
    int page;
    while (read_token(file, reader, token)) {
        if (!parse_number(token, 0, MAXIMUM_PAGE, &page)) {
            snprintf(problem, sizeof problem, "expected a page number from 0 to %d", MAXIMUM_PAGE);
            return fail(reader, problem, token);
        }
        if (!add_reference(string, page))
            return is_too_long(reader);
    }
    return true;
}

bool read_pages(FILE *file, const char *file_name, struct reference_string *string, char *error,
                size_t error_size) {
    struct reader reader = {file_name, 1, error, error_size};
    *string = (struct reference_string){.pages = NULL};
    return finish_reading(&reader, file, read_all_pages(file, &reader, string), string);
}

// ---------------------------------------------------------------- traces

static bool parse_address(const char *text, unsigned long *address) {
    bool hexadecimal = text[0] == '0' && (text[1] == 'x' || text[1] == 'X');
    const char *digits = hexadecimal ? text + 2 : text;
    char *end;
    if (*digits == '\0' ||
        strspn(digits, hexadecimal ? "0123456789abcdefABCDEF" : "0123456789") != strlen(digits))
        return false;
    errno = 0;
    *address = strtoul(digits, &end, hexadecimal ? 16 : 10);
    return errno == 0 && *address <= MAXIMUM_ADDRESS;
}

static bool read_access(const struct reader *reader, char *line, int page_size,
                        struct reference_string *string) {
    const char *kind = strtok(line, SEPARATORS), *address_text = strtok(NULL, SEPARATORS);
    const char *size_text = address_text != NULL ? strtok(NULL, SEPARATORS) : NULL;
    unsigned long address, page = (unsigned long)page_size;
    int size = 4;
    if (strlen(kind) != 1 || strchr("IRWirw", *kind) == NULL)
        return fail(reader, "an access starts with I, R or W, and this one with", kind);
    if (address_text == NULL || !parse_address(address_text, &address))
        return fail(reader, "expected an address of 32 bits, in hexadecimal with 0x or in decimal",
                    address_text != NULL ? address_text : "there is none");
    if (size_text != NULL && !parse_number(size_text, 1, MAXIMUM_ACCESS, &size))
        return fail(reader, "expected the size of the access, from 1 to 4096 bytes", size_text);
    if (size_text != NULL && strtok(NULL, SEPARATORS) != NULL)
        return fail(reader, "more than three fields; a comment starts with #", NULL);
    unsigned long last = (address + (unsigned long)size - 1) / page;
    for (unsigned long number = address / page; number <= last; number++)
        if (!add_reference(string, (int)number))
            return is_too_long(reader);
    return true;
}

static bool read_all_accesses(FILE *file, struct reader *reader, int page_size,
                              struct reference_string *string) {
    char line[LINE_SIZE];
    while (fgets(line, sizeof line, file) != NULL) {
        reader->line++;
        if (strchr(line, '\n') == NULL && !feof(file))
            return fail(reader, "the line is too long", NULL);
        line[strcspn(line, "#")] = '\0';
        if (line[strspn(line, SEPARATORS)] != '\0' && !read_access(reader, line, page_size, string))
            return false;
    }
    return true;
}

bool read_trace(FILE *file, const char *file_name, int page_size, struct reference_string *string,
                char *error, size_t error_size) {
    struct reader reader = {file_name, 0, error, error_size};
    *string = (struct reference_string){.pages = NULL};
    return finish_reading(&reader, file, read_all_accesses(file, &reader, page_size, string), string);
}

// ---------------------------------------------------------------- generation

void generate_references(const struct locality_model *model, struct reference_string *string) {
    uint64_t state = model->seed;
    int first = random_below(&state, model->pages);
    *string = (struct reference_string){.pages = NULL};
    for (int i = 0; i < model->count; i++) {
        if (i > 0 && random_below(&state, model->stay) == 0)
            first = random_below(&state, model->pages);
        int page;
        if (random_below(&state, 100) < model->strays)
            page = random_below(&state, model->pages);
        else // after the last page comes page 0
            page = (first + random_below(&state, model->locality)) % model->pages;
        add_reference(string, page);
    }
    number_pages(string);
}

void write_references(FILE *file, const struct reference_string *string) {
    for (int i = 0; i < string->count; i++)
        fprintf(file, "%d%c", string->pages[i], i % 20 == 19 || i == string->count - 1 ? '\n' : ' ');
}

void free_references(struct reference_string *string) {
    free(string->pages);
    free(string->indexes);
    *string = (struct reference_string){.pages = NULL};
}
