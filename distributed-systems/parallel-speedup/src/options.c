#include "options.h"

#include <ctype.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Whether `flags`, a list with spaces, has the whole word `flag`. */
static bool has_flag(const char *flags, const char *flag) {
    size_t length = strlen(flag);
    for (const char *at = strstr(flags, flag); at != NULL; at = strstr(at + 1, flag)) {
        if ((at == flags || at[-1] == ' ') && (at[length] == ' ' || at[length] == '\0')) {
            return true;
        }
    }
    return false;
}

/* A number from low to high, perhaps with Ki or Mi behind it, which ends at `end` or at a comma. */
static bool read_number(const char **text, uint64_t low, uint64_t high, uint64_t *value) {
    if (!isdigit((unsigned char)**text)) {
        return false;
    }
    char *rest;
    errno = 0;
    unsigned long long number = strtoull(*text, &rest, 10);
    unsigned long long unit = 1;
    if (strncmp(rest, "Ki", 2) == 0) {
        unit = 1024;
        rest += 2;
    } else if (strncmp(rest, "Mi", 2) == 0) {
        unit = 1024 * 1024;
        rest += 2;
    }
    if (errno != 0 || (*rest != '\0' && *rest != ',') || number > high / unit || number * unit < low) {
        return false;
    }
    *text = rest;
    *value = number * unit;
    return true;
}

/* One to MAX_LIST numbers with commas between them. */
static bool read_list(const char *text, uint64_t low, uint64_t high, uint64_t *values, size_t *count) {
    *count = 0;
    for (;;) {
        if (*count == MAX_LIST || !read_number(&text, low, high, &values[*count])) {
            return false;
        }
        (*count)++;
        if (*text == '\0') {
            return true;
        }
        text++;
    }
}

static bool read_value(const char *flag, const char *value, options *o) {
    uint64_t list[MAX_LIST];
    size_t count;
    if (strcmp(flag, "--size") == 0) {
        if (!read_list(value, 0, MAX_SCAN, list, &o->size_count)) {
            fprintf(stderr,
                    "speedup: --size takes numbers from 0 to 256Mi with commas, as in 1000,64Ki,4Mi\n");
            return false;
        }
        for (size_t i = 0; i < o->size_count; i++) {
            o->sizes[i] = (size_t)list[i];
        }
    } else if (strcmp(flag, "--workers") == 0) {
        if (!read_list(value, 1, MAX_WORKERS, list, &o->worker_count)) {
            fprintf(stderr, "speedup: --workers takes numbers from 1 to %d with commas, as in 1,2,4\n",
                    MAX_WORKERS);
            return false;
        }
        for (size_t i = 0; i < o->worker_count; i++) {
            o->workers[i] = (int)list[i];
        }
    } else if (strcmp(flag, "--runs") == 0) {
        if (!read_list(value, 1, MAX_RUNS, list, &count) || count != 1 || list[0] % 2 == 0) {
            fprintf(stderr,
                    "speedup: --runs takes an odd number from 1 to %d, so that one run is in the middle\n",
                    MAX_RUNS);
            return false;
        }
        o->runs = (int)list[0];
    } else if (strcmp(flag, "--seed") == 0) {
        if (!read_list(value, 0, UINT32_MAX, list, &count) || count != 1) {
            fprintf(stderr, "speedup: --seed takes a number from 0 to %u\n", UINT32_MAX);
            return false;
        }
        o->seed = list[0];
    } else if (strcmp(flag, "--kernel") == 0) {
        for (o->kernel = 0; o->kernel < KERNEL_COUNT && strcmp(value, kernel_name(o->kernel)) != 0;
             o->kernel++) {
        }
        if (o->kernel == KERNEL_COUNT) {
            fprintf(stderr, "speedup: --kernel is textbook, rows or blocked\n");
            return false;
        }
    } else if (strcmp(flag, "--join") == 0) {
        for (o->join = 0; o->join < JOIN_COUNT && strcmp(value, join_name(o->join)) != 0; o->join++) {
        }
        if (o->join == JOIN_COUNT) {
            fprintf(stderr, "speedup: --join is chain, doubling or library\n");
            return false;
        }
    } else { /* --out */
        o->out = value;
    }
    return true;
}

bool read_options(int argc, char **argv, int first, const char *flags, bool takes_file, options *o) {
    *o = (options){.seed = 1, .kernel = KERNEL_BLOCKED, .join = JOIN_DOUBLING, .out = "build/study"};
    for (int i = first; i < argc; i++) {
        const char *flag = argv[i];
        if (strcmp(flag, "--no-color") == 0) {
            o->no_color = true;
        } else if (strcmp(flag, "--help") == 0) {
            o->help = true;
        } else if (flag[0] != '-' && takes_file && o->file == NULL) {
            o->file = flag;
        } else if (flag[0] != '-' || !has_flag(flags, flag)) {
            fprintf(stderr, "speedup: %s does not take %s; it takes %s\n", argv[1], flag,
                    *flags == '\0' ? "no options" : flags);
            return false;
        } else if (strcmp(flag, "--quick") == 0) {
            o->quick = true;
        } else if (i + 1 == argc) {
            fprintf(stderr, "speedup: %s needs a value\n", flag);
            return false;
        } else if (!read_value(flag, argv[++i], o)) {
            return false;
        }
    }
    return true;
}

const char *size_text(size_t size, char *buffer) {
    const size_t kibi = 1024;
    if (size >= kibi * kibi && size % (kibi * kibi) == 0) {
        snprintf(buffer, SIZE_TEXT, "%zuMi", size / kibi / kibi);
    } else if (size >= 64 * kibi && size % kibi == 0) {
        snprintf(buffer, SIZE_TEXT, "%zuKi", size / kibi);
    } else {
        snprintf(buffer, SIZE_TEXT, "%zu", size);
    }
    return buffer;
}
