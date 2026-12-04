#include "measurement.h"

#include <errno.h>
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>

static const char *const header =
    "study,problem,variant,program,size,workers,runs,median_s,fastest_s,slowest_s,"
    "compute_s,busiest";

const char *method_name(method m) {
    static const char *const names[METHOD_COUNT] = {"sequential", "openmp", "openmp-dynamic", "mpi"};
    return names[m];
}

const char *method_title(method m) {
    static const char *const titles[METHOD_COUNT] = {"sequential", "OpenMP", "OpenMP, dynamic", "MPI"};
    return titles[m];
}

void add_measurement(measurements *all, const measurement *m) {
    if (all->count == all->room) {
        all->room = all->room == 0 ? 64 : 2 * all->room;
        measurement *rows = realloc(all->rows, all->room * sizeof *rows);
        if (rows == NULL) {
            fputs("speedup: no memory for the measurements\n", stderr);
            exit(EXIT_FAILURE);
        }
        all->rows = rows;
    }
    all->rows[all->count++] = *m;
}

void free_measurements(measurements *all) {
    free(all->rows);
    *all = (measurements){0};
}

bool write_csv(const char *path, const measurements *all) {
    FILE *out = fopen(path, "w");
    if (out == NULL) {
        fprintf(stderr, "speedup: cannot write %s: %s\n", path, strerror(errno));
        return false;
    }
    fprintf(out, "# %s\n%s\n", all->machine, header);
    for (size_t i = 0; i < all->count; i++) {
        const measurement *m = &all->rows[i];
        fprintf(out, "%s,%s,%s,%s,%" PRIu64 ",%d,%d,%.9f,%.9f,%.9f,%.9f,%" PRIu64 "\n", m->study, m->problem,
                m->variant, method_name(m->method), m->size, m->workers, m->runs, m->median, m->fastest,
                m->slowest, m->compute, m->busiest);
    }
    bool good = !ferror(out);
    return fclose(out) == 0 && good;
}

static bool read_row(const char *line, measurement *m) {
    char name[16];
    char rest;
    if (sscanf(line, "%15[^,],%15[^,],%15[^,],%15[^,],%" SCNu64 ",%d,%d,%lf,%lf,%lf,%lf,%" SCNu64 " %c",
               m->study, m->problem, m->variant, name, &m->size, &m->workers, &m->runs, &m->median,
               &m->fastest, &m->slowest, &m->compute, &m->busiest, &rest) != 12) {
        return false;
    }
    for (m->method = 0; m->method < METHOD_COUNT && strcmp(name, method_name(m->method)) != 0; m->method++) {
    }
    return m->method < METHOD_COUNT && m->workers >= 1 && m->median > 0.0 && m->compute > 0.0;
}

bool read_csv(const char *path, measurements *all) {
    *all = (measurements){0};
    FILE *in = fopen(path, "r");
    if (in == NULL) {
        fprintf(stderr, "speedup: cannot read %s: %s\n", path, strerror(errno));
        return false;
    }
    char line[512];
    bool good = true;
    for (int number = 1; good && fgets(line, sizeof line, in) != NULL; number++) {
        line[strcspn(line, "\r\n")] = '\0';
        measurement m;
        if (number == 1 && strncmp(line, "# ", 2) == 0) {
            snprintf(all->machine, sizeof all->machine, "%.255s", line + 2);
        } else if (number == 2 && strcmp(line, header) == 0) {
            continue;
        } else if (number > 2 && read_row(line, &m)) {
            add_measurement(all, &m);
        } else {
            fprintf(stderr, "speedup: %s, line %d: this is not a measurement of `speedup study`\n", path,
                    number);
            good = false;
        }
    }
    fclose(in);
    if (good && all->count == 0) {
        fprintf(stderr, "speedup: %s has no measurements\n", path);
        good = false;
    }
    if (!good) {
        free_measurements(all);
    }
    return good;
}
