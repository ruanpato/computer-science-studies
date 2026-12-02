#include "report.h"
#include "../cpu-scheduling/support.h"
#include <stdlib.h>
#include <string.h>
#define PLOT_ROWS 20
#define PLOT_COLUMN 4    // characters from one number of frames to the next
#define SEVERAL_MARK '*' // two or more policies at the same point

static double percentage(int faults, const struct reference_string *string) {
    return 100.0 * faults / string->count;
}

static void print_title(const char *title) {
    start_colour(BOLD);
    printf("\n%s", title);
    end_colour();
}

void print_faults(const struct reference_string *string, int faults) {
    print_title("Page faults");
    printf("\n%d of %d references, a fault rate of %.2f %%\n", faults, string->count,
           percentage(faults, string));
    printf("%d at the first use of a page, and %d to bring back a page that had left\n", string->distinct,
           faults - string->distinct);
}

// ---------------------------------------------------------------- reference by reference

static bool is_clock(const struct verbose_trace *trace) {
    return strcmp(trace->policy->name, "clock") == 0;
}

static void print_frame(const struct verbose_trace *trace, const struct memory *memory, int frame,
                        const struct step *step) {
    const struct frame *shown = &memory->frames[frame];
    bool clock = is_clock(trace);
    printf(" %c", clock && frame == memory->hand ? '>' : ' ');
    if (shown->index < 0) {
        printf("%*s ", trace->page_width, "-");
        return;
    }
    if (frame == step->frame)
        start_colour(step->fault ? RED : GREEN);
    printf("%*d", trace->page_width, memory->string->pages[shown->used]);
    if (frame == step->frame)
        end_colour();
    putchar(clock && shown->referenced ? '\'' : ' ');
}

static void print_verbose_step(void *context, const struct memory *memory, const struct step *step) {
    const struct verbose_trace *trace = context;
    printf("%5d  %*d  ", memory->now + 1, trace->page_width > 4 ? trace->page_width : 4,
           memory->string->pages[memory->now]);
    for (int frame = 0; frame < memory->frame_count; frame++)
        print_frame(trace, memory, frame, step);
    start_colour(step->fault ? RED : GREEN);
    printf("  %s", step->fault ? "fault" : "hit");
    end_colour();
    if (step->evicted >= 0)
        printf(": %d leaves, %s", step->evicted, step->why);
    else if (step->fault)
        printf(": a free frame");
    printf("\n");
}

struct observer show_each_reference(struct verbose_trace *trace, const struct reference_string *string,
                                    const struct policy *policy, int frames) {
    char text[16];
    trace->policy = policy;
    trace->page_width = 1;
    for (int i = 0; i < string->count; i++) {
        int width = snprintf(text, sizeof text, "%d", string->pages[i]);
        if (width > trace->page_width)
            trace->page_width = width;
    }
    print_title("Reference by reference");
    if (is_clock(trace))
        printf(" (' a page used since the hand last passed, > where the hand is)");
    start_colour(BOLD);
    printf("\n%5s  %*s  ", "#", trace->page_width > 4 ? trace->page_width : 4, "page");
    for (int frame = 0; frame < frames; frame++)
        printf("%*d%s", trace->page_width + 2, frame, frame + 1 < frames ? " " : "");
    end_colour();
    printf("\n");
    return (struct observer){print_verbose_step, trace};
}

// ---------------------------------------------------------------- one row for each number of frames

struct sweep sweep_frames(const struct reference_string *string, int min_frames, int max_frames, int step) {
    size_t rows = (size_t)((max_frames - min_frames) / step) + 2;
    struct sweep sweep = {.row_count = 0};
    sweep.frames = resize_array(NULL, rows, sizeof *sweep.frames);
    sweep.faults = resize_array(NULL, rows * (size_t)policy_count, sizeof *sweep.faults);
    for (int frames = min_frames, last = 0; last < max_frames; frames = (frames / step + 1) * step) {
        int row = sweep.row_count++;
        last = frames < max_frames ? frames : max_frames;
        sweep.frames[row] = last;
        for (int i = 0; i < policy_count; i++)
            sweep.faults[row * policy_count + i] = count_faults(string, &policies[i], last, NULL);
    }
    return sweep;
}

void free_sweep(struct sweep *sweep) {
    free(sweep->frames);
    free(sweep->faults);
    *sweep = (struct sweep){.frames = NULL};
}

// Whether a policy has more faults here than with the smaller number of frames of the row above.
static bool is_anomaly(const struct sweep *sweep, int row, int policy) {
    return row > 0 &&
           sweep->faults[row * policy_count + policy] > sweep->faults[(row - 1) * policy_count + policy];
}

static void print_sweep_row(const struct reference_string *string, const struct sweep *sweep, int row) {
    printf("%6d", sweep->frames[row]);
    for (int i = 0; i < policy_count; i++) {
        bool anomaly = is_anomaly(sweep, row, i);
        if (anomaly)
            start_colour(RED);
        printf("  %7d%c", sweep->faults[row * policy_count + i], anomaly ? '!' : ' ');
        if (anomaly)
            end_colour();
    }
    printf(" ");
    for (int i = 0; i < policy_count; i++)
        printf("  %7.2f %%", percentage(sweep->faults[row * policy_count + i], string));
    printf("\n");
}

static void print_anomalies(const struct sweep *sweep) {
    for (int i = 0; i < policy_count; i++)
        for (int row = 1; row < sweep->row_count; row++)
            if (is_anomaly(sweep, row, i)) {
                start_colour(YELLOW);
                printf("\nBelady's anomaly: %s has %d faults with %d frames and %d with %d.",
                       policies[i].name, sweep->faults[(row - 1) * policy_count + i], sweep->frames[row - 1],
                       sweep->faults[row * policy_count + i], sweep->frames[row]);
                end_colour();
            }
}

void print_sweep(const struct reference_string *string, const struct sweep *sweep) {
    start_colour(BOLD);
    printf("\n%6s  %-*s  %s\n%6s", "", 10 * policy_count - 2, "page faults", " fault rate", "frames");
    for (int i = 0; i < policy_count; i++)
        printf("  %7s ", policies[i].name);
    printf(" ");
    for (int i = 0; i < policy_count; i++)
        printf("  %9s", policies[i].name);
    end_colour();
    printf("\n");
    for (int row = 0; row < sweep->row_count; row++)
        print_sweep_row(string, sweep, row);
    print_anomalies(sweep);
    printf("\nWith one frame for each of the %d pages, a page faults only at its first use: %.2f %%.\n",
           string->distinct, percentage(string->distinct, string));
}

// ---------------------------------------------------------------- the plot

static const char *const policy_colours[] = {YELLOW, GREEN, BLUE, MAGENTA};

// The top of the plot: the smallest of these that no fault rate passes.
static int choose_top(const struct reference_string *string, const struct sweep *sweep) {
    static const int tops[] = {1, 2, 5, 10, 20, 40, 60, 80};
    double highest = 0;
    for (int i = 0; i < sweep->row_count * policy_count; i++)
        if (percentage(sweep->faults[i], string) > highest)
            highest = percentage(sweep->faults[i], string);
    for (size_t i = 0; i < sizeof tops / sizeof tops[0]; i++)
        if (highest <= tops[i])
            return tops[i];
    return 100;
}

// The policy whose point falls in this cell, -1 for none, or policy_count for more than one.
static int find_point(const struct reference_string *string, const struct sweep *sweep, int top, int row,
                      int level) {
    int found = -1;
    for (int i = 0; i < policy_count; i++) {
        double height = percentage(sweep->faults[row * policy_count + i], string) / top * PLOT_ROWS;
        if ((int)(height + 0.5) == level)
            found = found < 0 ? i : policy_count;
    }
    return found;
}

static char policy_mark(int policy) {
    return (char)(policies[policy].name[0] - 'a' + 'A');
}

static void print_point(int policy) {
    if (policy < 0) {
        printf("%*s", PLOT_COLUMN, "");
        return;
    }
    printf("%*s", PLOT_COLUMN - 1, "");
    if (policy < policy_count)
        start_colour(policy_colours[policy]);
    putchar(policy < policy_count ? policy_mark(policy) : SEVERAL_MARK);
    if (policy < policy_count)
        end_colour();
}

void plot_sweep(const struct reference_string *string, const struct sweep *sweep) {
    print_title("Fault rate against the number of frames");
    printf("\n");
    int top = choose_top(string, sweep);
    for (int level = PLOT_ROWS; level >= 0; level--) {
        int last = sweep->row_count - 1;
        while (last >= 0 && find_point(string, sweep, top, last, level) < 0)
            last--;
        if (level % 2 == 0)
            printf("%5.1f %% |", (double)level * top / PLOT_ROWS);
        else
            printf("%7s |", "");
        for (int row = 0; row <= last; row++)
            print_point(find_point(string, sweep, top, row, level));
        printf("\n");
    }
    printf("%7s +", "");
    for (int i = 0; i < sweep->row_count * PLOT_COLUMN; i++)
        putchar('-');
    printf("\n%9s", "frames");
    for (int row = 0; row < sweep->row_count; row++)
        printf("%*d", PLOT_COLUMN, sweep->frames[row]);
    printf("\n\n");
    for (int i = 0; i < policy_count; i++) {
        start_colour(policy_colours[i]);
        printf("%c", policy_mark(i));
        end_colour();
        printf(" %s, ", policies[i].name);
    }
    printf("%c more than one\n", SEVERAL_MARK);
}

// ---------------------------------------------------------------- the working set

static int round_up(double number) {
    int whole = (int)number;
    return whole < number ? whole + 1 : whole;
}

void print_working_sets(const struct reference_string *string) {
    const struct policy *lru = find_policy("lru");
    start_colour(BOLD);
    printf("\n%7s  %7s  %10s  %10s  %12s  %6s  %10s\n", "window", "faults", "fault rate", "mean pages",
           "most pages", "frames", "lru faults");
    end_colour();
    for (int window = 1;; window *= 2) {
        struct working_set set = follow_working_set(string, window);
        int frames = round_up(set.mean_size);
        printf("%7d  %7d  %8.2f %%  %10.2f  %12d  %6d  %10d\n", window, set.faults,
               percentage(set.faults, string), set.mean_size, set.largest_size, frames,
               count_faults(string, lru, frames, NULL));
        if (set.faults == string->distinct || window >= string->count)
            break;
    }
    printf("\nA window of n keeps in memory the pages of the last n references. The last two columns are LRU "
           "with\n"
           "a fixed number of frames: the mean of the working set, rounded up.\n");
}
