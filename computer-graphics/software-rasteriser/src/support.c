#include "support.h"

#include <errno.h>
#include <limits.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static const char SPACES[] = " \t\r\n\v\f";

bool fail(error *problem, const char *format, ...) {
    va_list values;
    va_start(values, format);
    vsnprintf(problem->text, sizeof problem->text, format, values);
    va_end(values);
    return false;
}

static void *check(void *memory) {
    if (memory == NULL) {
        fputs("there is not enough memory\n", stderr);
        exit(1);
    }
    return memory;
}

// The room doubles at each power of two, so a list of n items is copied a number of times that grows as log
// n.
void *with_room(void *items, int count, size_t item_size) {
    if (count == INT_MAX / 2) {
        check(NULL);
    }
    if ((count & (count - 1)) == 0) {
        size_t room = count == 0 ? 1 : 2 * (size_t)count;
        items = room > SIZE_MAX / item_size ? check(NULL) : check(realloc(items, room * item_size));
    }
    memset((char *)items + (size_t)count * item_size, 0, item_size);
    return items;
}

void *allocate(size_t count, size_t item_size) {
    return check(calloc(count > 0 ? count : 1, item_size));
}

bool open_lines(lines *in, const char *path, error *problem) {
    in->file = fopen(path, "r");
    in->path = path;
    in->number = 0;
    in->count = 0;
    return in->file != NULL || fail(problem, "%s: %s", path, strerror(errno));
}

int next_line(lines *in, error *problem) {
    while (fgets(in->text, sizeof in->text, in->file) != NULL) {
        in->number++;
        in->count = 0;
        if (strchr(in->text, '\n') == NULL && strlen(in->text) == sizeof in->text - 1) {
            fail_line(in, problem, "the line has more than %d characters", LINE_LENGTH - 2);
            return -1;
        }
        char *word = in->text + strspn(in->text, SPACES);
        while (*word != '\0' && !(*word == '#' && (in->count == 0 || strchr(SPACES, word[1]) != NULL))) {
            if (in->count == MAX_WORDS) {
                fail_line(in, problem, "the line has more than %d words", MAX_WORDS);
                return -1;
            }
            in->words[in->count++] = word;
            word += strcspn(word, SPACES);
            if (*word != '\0') {
                *word++ = '\0';
            }
            word += strspn(word, SPACES);
        }
        if (in->count > 0) {
            return 1;
        }
    }
    if (ferror(in->file)) {
        fail(problem, "%s: cannot be read after line %d: %s", in->path, in->number, strerror(errno));
        return -1;
    }
    return 0;
}

void close_lines(lines *in) {
    fclose(in->file);
}

bool fail_line(const lines *in, error *problem, const char *format, ...) {
    char text[256];
    va_list values;
    va_start(values, format);
    vsnprintf(text, sizeof text, format, values);
    va_end(values);
    return fail(problem, "%.200s, line %d: %s", in->path, in->number, text);
}

bool read_number(const char *word, double *value) {
    char *end;
    *value = strtod(word, &end);
    return end != word && *end == '\0' && *value >= -1e9 && *value <= 1e9;
}

bool read_integer(const char *word, int least, int most, int *value) {
    char *end;
    errno = 0;
    long number = strtol(word, &end, 10);
    if (end == word || *end != '\0' || errno != 0 || number < least || number > most) {
        return false;
    }
    *value = (int)number;
    return true;
}

bool path_beside(const char *from, const char *name, char *path, size_t size) {
    const char *slash = strrchr(from, '/');
    int folder = slash == NULL || name[0] == '/' ? 0 : (int)(slash - from) + 1;
    int written = snprintf(path, size, "%.*s%s", folder, from, name);
    return written >= 0 && (size_t)written < size;
}
