#include "report.h"

#include <inttypes.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

#include "chart.h"
#include "options.h"
#include "stats.h"

static const char *bold = "", *dim = "", *plain = "";

static bool is_study(const measurement *m, const char *study) {
    return strcmp(m->study, study) == 0;
}

static bool is_multiply(const measurement *m) {
    return strcmp(m->problem, "multiply") == 0;
}

/* What the sequential program does for a problem of this size, in products or additions. */
static double work_of(const measurement *m) {
    double n = (double)m->size;
    return is_multiply(m) ? n * n * n : n;
}

/* How much more work m is than base: 1 unless the study is a weak one. */
static double growth(const measurement *base, const measurement *m) {
    return m->size == base->size ? 1.0 : work_of(m) / work_of(base);
}

double measured_speedup(const measurement *base, const measurement *m, bool compute_only) {
    return growth(base, m) * speedup(base->median, compute_only ? m->compute : m->median);
}

double work_limit(const measurement *base, const measurement *m) {
    return m->busiest > 0 ? growth(base, m) * (double)base->busiest / (double)m->busiest : 1.0;
}

/* The rows that belong together: the same study and problem and, outside of a weak study, the same size.
   Returns where they end, and finds the sequential one among them, or NULL. */
static size_t group_end(const measurements *all, size_t first, const measurement **base) {
    const measurement *a = &all->rows[first];
    size_t end = first;
    *base = NULL;
    while (end < all->count) {
        const measurement *b = &all->rows[end];
        if (strcmp(a->study, b->study) != 0 || strcmp(a->problem, b->problem) != 0 ||
            (a->size != b->size && !is_study(a, "weak"))) {
            break;
        }
        if (*base == NULL && b->method == SEQUENTIAL) {
            *base = b;
        }
        end++;
    }
    return end;
}

static void print_bar(double part) {
    int cells = (int)lround(10.0 * fmax(0.0, fmin(1.0, part)));
    for (int i = 0; i < cells; i++) {
        printf("█");
    }
}

static void print_row(const measurement *base, const measurement *m, bool weak) {
    char size[SIZE_TEXT];
    bool sequential = m->method == SEQUENTIAL;
    printf("%s  %-16s %7d %8s %10.3f %9.3f %9.3f", sequential ? dim : "", method_title(m->method), m->workers,
           size_text((size_t)m->size, size), 1e3 * m->median, 1e3 * m->fastest, 1e3 * m->slowest);
    if (sequential) {
        printf("%s\n", plain);
        return;
    }
    double s = measured_speedup(base, m, false);
    printf(" %8.2f %6.2f %8.0f %%", s, work_limit(base, m), 100.0 * efficiency(s, m->workers));
    if (!weak) {
        double serial = m->workers > 1 ? 100.0 * serial_fraction(s, m->workers) : 0.0;
        if (m->workers == 1) {
            printf(" %8s", "");
        } else if (serial > 100.0) {
            printf(" %8s", "> 100 %"); /* slower than the sequential program */
        } else {
            printf(" %6.1f %%", serial);
        }
    }
    if (m->method == MPI) {
        printf(" %9.2f  ", measured_speedup(base, m, true));
    } else {
        printf(" %9s  ", "");
    }
    print_bar(efficiency(s, m->workers));
    printf("\n");
}

/* Fits Amdahl's law to the rows of one program, and says what it expects for the most workers. Needs two
   numbers of workers above 1. Returns whether it printed something, under a heading if it is the first. */
static bool print_fit(const measurement *base, const measurement *rows, size_t count, method program,
                      bool compute_only, bool first) {
    int workers[MAX_LIST];
    double speedups[MAX_LIST];
    size_t found = 0;
    for (size_t i = 0; i < count && found < MAX_LIST; i++) {
        if (rows[i].method == program && rows[i].workers > 1) {
            workers[found] = rows[i].workers;
            speedups[found++] = measured_speedup(base, &rows[i], compute_only);
        }
    }
    if (found < 2) {
        return false;
    }
    if (first) {
        printf("\n%s  The serial part that fits best in Amdahl's law:%s\n", dim, plain);
    }
    double f = fit_amdahl(found, workers, speedups);
    printf("  %-22s ", compute_only ? "MPI without the copies" : method_title(program));
    if (f <= 0.0) {
        printf("none: each worker is as fast as the sequential program, or faster\n");
        return true;
    }
    if (f >= 1.0) {
        printf("none: it is slower than the sequential program\n");
        return true;
    }
    printf("%5.1f %%  with %d workers the law gives %5.2f, measured %5.2f; never more than %.1f\n", 100.0 * f,
           workers[found - 1], amdahl(f, workers[found - 1]), speedups[found - 1], 1.0 / f);
    return true;
}

static void print_scaling(const measurement *rows, size_t count, const measurement *base) {
    char size[SIZE_TEXT];
    bool weak = is_study(rows, "weak");
    if (base == NULL) {
        printf("\nThe rows of %s for %s have no sequential one to compare with.\n", rows->study,
               rows->problem);
        return;
    }
    size_text((size_t)base->size, size);
    if (is_multiply(rows)) {
        printf("\n%sMatrix multiplication, %s × %s, %s loops", bold, size, size, rows->variant);
    } else {
        printf("\n%sPrefix sum of %s numbers", bold, size);
    }
    printf("%s%s\n", weak ? " for one worker, and more for more" : "", plain);
    if (rows->runs == 1) {
        printf("%sone run, in milliseconds%s\n\n", dim, plain);
    } else {
        printf("%smedian, fastest and slowest of %d runs, in milliseconds%s\n\n", dim, rows->runs, plain);
    }
    printf("  %-16s %7s %8s %10s %9s %9s %8s %6s %10s%s %9s\n", "program", "workers", "size", "median",
           "fastest", "slowest", "speedup", "limit", "efficiency", weak ? "" : "   serial", "no copies");
    for (size_t i = 0; i < count; i++) {
        print_row(base, &rows[i], weak);
    }
    if (!weak) {
        bool some = false;
        for (method m = OPENMP; m < METHOD_COUNT; m++) {
            some = print_fit(base, rows, count, m, false, !some) || some;
        }
        print_fit(base, rows, count, MPI, true, !some);
    }
}

static void print_kernels(const measurement *rows, size_t count, bool heading) {
    if (heading) {
        printf("\n%sThree orders of the loops of the multiplication, in one thread%s\n", bold, plain);
        printf("%smedian of %d runs%s\n\n", dim, rows->runs, plain);
        printf("  %8s  %-9s %11s %15s %18s\n", "size", "loops", "median, ms", "ns per product",
               "times the fastest");
    }
    double fastest = rows->median;
    for (size_t i = 1; i < count; i++) {
        fastest = fmin(fastest, rows[i].median);
    }
    for (size_t i = 0; i < count; i++) {
        const measurement *m = &rows[i];
        printf("  %8" PRIu64 "  %-9s %11.2f %15.3f %18.2f\n", m->size, m->variant, 1e3 * m->median,
               1e9 * m->median / fmax(work_of(m), 1.0), m->median / fastest);
    }
}

static void print_joins(const measurement *rows, size_t count) {
    printf("\n%sThe step between the processes: what is to the left of each one%s\n", bold, plain);
    printf("%smedian of many joins%s\n\n", dim, plain);
    printf("  %9s  %-22s %9s %11s\n", "processes", "how", "messages", "median, µs");
    for (size_t i = 0; i < count; i++) {
        const measurement *m = &rows[i];
        if (strcmp(m->variant, join_name(JOIN_LIBRARY)) == 0) {
            printf("  %9d  %-22s %9s %11.2f\n", m->workers, "MPI_Scan", "", 1e6 * m->median);
        } else {
            bool chain = strcmp(m->variant, join_name(JOIN_CHAIN)) == 0;
            printf("  %9d  %-22s %9" PRIu64 " %11.2f\n", m->workers,
                   chain ? "a chain" : "doubling the distance", m->busiest, 1e6 * m->median);
        }
    }
}

void print_report(const measurements *all, bool colours) {
    bold = colours ? "\033[1m" : "";
    dim = colours ? "\033[2m" : "";
    plain = colours ? "\033[0m" : "";
    if (all->machine[0] != '\0') {
        printf("%s%s%s\n", dim, all->machine, plain);
    }
    const measurement *base;
    for (size_t first = 0, end; first < all->count; first = end) {
        const measurement *rows = &all->rows[first];
        end = group_end(all, first, &base);
        if (is_study(rows, "kernels")) {
            print_kernels(rows, end - first, first == 0 || !is_study(rows - 1, "kernels"));
        } else if (is_study(rows, "join")) {
            print_joins(rows, end - first);
        } else {
            print_scaling(rows, end - first, base);
        }
    }
}

/* One panel: the lines of a group of rows. */
static void fill_panel(const measurement *rows, size_t count, const measurement *base, bool as_efficiency,
                       panel *p) {
    static const struct {
        const char *name;
        method method;
        bool limit, compute_only;
        int colour;
        bool dashed;
    } lines[] = {
        {"limit of OpenMP", OPENMP, true, false, GREY, false},
        {"limit of MPI", MPI, true, false, GREY, true},
        {"OpenMP", OPENMP, false, false, 0, false},
        {"OpenMP, dynamic", OPENMP_DYNAMIC, false, false, 2, false},
        {"MPI", MPI, false, false, 1, false},
        {"MPI without the copies", MPI, false, true, 1, true},
    };
    char size[SIZE_TEXT];
    *p = (panel){0};
    size_text((size_t)base->size, size);
    const char *each = is_study(rows, "weak") ? " for each worker" : "";
    if (is_multiply(rows)) {
        snprintf(p->title, sizeof p->title, "%s × %s%s", size, size,
                 *each == '\0' ? "" : ", and as much for each");
    } else {
        snprintf(p->title, sizeof p->title, "%s numbers%s", size, each);
    }
    for (size_t k = 0; k < sizeof lines / sizeof *lines; k++) {
        series s = {.name = lines[k].name, .colour = lines[k].colour, .dashed = lines[k].dashed};
        for (size_t i = 0; i < count && s.count < MAX_POINTS; i++) {
            const measurement *m = &rows[i];
            if (m->method == lines[k].method) {
                double y =
                    lines[k].limit ? work_limit(base, m) : measured_speedup(base, m, lines[k].compute_only);
                s.x[s.count] = m->workers;
                s.y[s.count++] = as_efficiency ? 100.0 * efficiency(y, m->workers) : y;
            }
        }
        if (s.count > 0) {
            p->series[p->series_count++] = s;
        }
    }
}

bool write_charts(const measurements *all, const char *folder) {
    static const struct {
        const char *study, *problem, *file, *title;
        bool as_efficiency;
    } charts[] = {
        {"strong", "multiply", "multiply-speedup.svg", "Matrix multiplication: speedup", false},
        {"strong", "multiply", "multiply-efficiency.svg", "Matrix multiplication: efficiency", true},
        {"strong", "scan", "scan-speedup.svg", "Prefix sum: speedup", false},
        {"strong", "scan", "scan-efficiency.svg", "Prefix sum: efficiency", true},
        {"weak", "multiply", "multiply-weak.svg", "Matrix multiplication: efficiency when the work grows",
         true},
        {"weak", "scan", "scan-weak.svg", "Prefix sum: efficiency when the work grows", true},
    };
    for (size_t c = 0; c < sizeof charts / sizeof *charts; c++) {
        static panel panels[MAX_PANELS]; /* a few kilobytes each */
        size_t count = 0;
        const measurement *base;
        for (size_t first = 0, end; first < all->count; first = end) {
            const measurement *rows = &all->rows[first];
            end = group_end(all, first, &base);
            if (count < MAX_PANELS && base != NULL && is_study(rows, charts[c].study) &&
                strcmp(rows->problem, charts[c].problem) == 0) {
                fill_panel(rows, end - first, base, charts[c].as_efficiency, &panels[count]);
                count += panels[count].series_count > 0;
            }
        }
        if (count == 0) {
            continue;
        }
        char path[4096];
        snprintf(path, sizeof path, "%s/%s", folder, charts[c].file);
        chart drawing = {
            .title = charts[c].title,
            .subtitle = all->machine,
            .x_label = "threads or processes",
            .y_label = charts[c].as_efficiency ? "efficiency, %" : "times as fast as the sequential program",
            .panels = panels,
            .panel_count = count,
        };
        if (!write_chart(path, &drawing)) {
            return false;
        }
        printf("%s\n", path);
    }
    return true;
}
