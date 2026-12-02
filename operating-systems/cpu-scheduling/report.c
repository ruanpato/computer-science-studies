#include "report.h"
#include "support.h"
#include <stdlib.h>
#include <string.h>
#define MAXIMUM_SEQUENCE 60 // segments shown before the rest is only counted

// ---------------------------------------------------------------- names and colours

static const int colour_digits[] = {2, 3, 4, 5, 6, 1};
#define DIGIT_COUNT (int)(sizeof colour_digits / sizeof colour_digits[0])

// Twelve colours: six of the terminal and their bright versions. The thirteenth process repeats the first.
static void start_process_colour(int process, bool filled) {
    int digit = colour_digits[process % DIGIT_COUNT];
    int bright = process / DIGIT_COUNT % 2 == 1 ? 60 : 0;
    char code[32];
    if (filled) // the letters and the background of one colour make a solid block
        snprintf(code, sizeof code, "%d;%d", 30 + bright + digit, 40 + bright + digit);
    else
        snprintf(code, sizeof code, "%d", 30 + bright + digit);
    start_colour(code);
}

static int name_width(const struct workload *workload) {
    int width = (int)strlen("process");
    for (int i = 0; i < workload->count; i++)
        if ((int)strlen(workload->processes[i].name) > width)
            width = (int)strlen(workload->processes[i].name);
    return width;
}

static void print_name(const struct workload *workload, int process, int width) {
    const char *name = workload->processes[process].name;
    int padding = width - (int)strlen(name);
    start_process_colour(process, false);
    printf("%s", name);
    end_colour();
    printf("%*s", padding > 0 ? padding : 0, "");
}

static void print_title(const char *title) {
    start_colour(BOLD);
    printf("\n%s", title);
    end_colour();
}

// ---------------------------------------------------------------- the chart

// Each cell of the chart stands for `units` of time and takes `columns` characters; one of the two is 1.
struct scale {
    int units, columns, cells;
};

// The n-th of 1, 2, 5, 10, 20, 50, 100 and so on.
static long long round_number(int n) {
    static const int firsts[] = {1, 2, 5};
    long long number = firsts[n % 3];
    for (int i = 0; i < n / 3; i++)
        number *= 10;
    return number;
}

static struct scale choose_scale(int end, int width) {
    struct scale scale = {1, 3, end};
    while (scale.columns > 1 && (long long)end * scale.columns > width)
        scale.columns--;
    for (int n = 0; scale.cells > width; n++) {
        scale.units = (int)round_number(n);
        scale.cells = (end - 1) / scale.units + 1;
    }
    return scale;
}

static void print_axis(struct scale scale, int margin) {
    char label[16];
    long long last = (long long)scale.cells * scale.units;
    int gap = snprintf(label, sizeof label, "%lld", last) + 2, n = 0;
    while (round_number(n) % scale.units != 0 ||
           round_number(n) / scale.units * scale.columns < (gap > 5 ? gap : 5))
        n++;
    int step = (int)(round_number(n) / scale.units); // cells from one label to the next
    printf("%*s", margin, "");
    for (int cell = 0; cell < scale.cells; cell += step) {
        int label_width = cell + step < scale.cells ? step * scale.columns : 0;
        printf("%-*lld", label_width, (long long)cell * scale.units);
    }
    printf("\n%*s", margin, "");
    for (int column = 0; column < scale.cells * scale.columns; column++)
        putchar(column % (step * scale.columns) == 0 ? '|' : '-');
    printf("\n");
}

// How long each process ran within each cell: one row of cells per process.
static int *running_times(const struct workload *workload, const struct schedule *schedule,
                          struct scale scale) {
    size_t size = (size_t)workload->count * (size_t)scale.cells;
    int *times = resize_array(NULL, size, sizeof *times);
    memset(times, 0, size * sizeof *times);
    for (int i = 0; i < schedule->segment_count; i++) {
        const struct segment *segment = &schedule->segments[i];
        for (int time = segment->start; time < segment->end;) {
            int cell = time / scale.units;
            long long cell_end = (long long)(cell + 1) * scale.units;
            int stop = cell_end < segment->end ? (int)cell_end : segment->end;
            times[segment->process * scale.cells + cell] += stop - time;
            time = stop;
        }
    }
    return times;
}

static void print_cells(const struct workload *workload, const struct schedule *schedule, struct scale scale,
                        int process, const int *times) {
    int arrival = workload->processes[process].arrival, finish = schedule->measures[process].finish;
    for (int cell = 0; cell < scale.cells; cell++) {
        long long start = (long long)cell * scale.units;
        if (start >= finish)
            break;
        char mark = ' ';
        if (times[cell] > 0)
            mark = times[cell] == scale.units ? '#' : '+';
        else if (arrival < start + scale.units)
            mark = '.';
        if (times[cell] > 0)
            start_process_colour(process, mark == '#');
        for (int column = 0; column < scale.columns; column++)
            putchar(mark);
        if (times[cell] > 0)
            end_colour();
    }
}

void print_chart(const struct workload *workload, const struct schedule *schedule, int width) {
    struct scale scale = choose_scale(schedule->end, width);
    int margin = name_width(workload) + 2;
    print_title("Gantt chart");
    if (scale.units == 1)
        printf(" (# running, . waiting; %d column%s per unit of time)\n", scale.columns,
               scale.columns > 1 ? "s" : "");
    else
        printf(" (# running, + running for part of the column, . waiting; %d units of time per column)\n",
               scale.units);
    print_axis(scale, margin);
    int *times = running_times(workload, schedule, scale);
    for (int i = 0; i < workload->count; i++) {
        print_name(workload, i, margin);
        print_cells(workload, schedule, scale, i, &times[i * scale.cells]);
        printf("\n");
    }
    free(times);
}

// ---------------------------------------------------------------- the sequence

// Process -1 is the idle CPU. Returns the column where the line is now.
static int print_step(const struct workload *workload, int process, int end, int column, int width) {
    char text[NAME_SIZE + 16];
    int length = snprintf(text, sizeof text, " [%s] %d",
                          process < 0 ? "idle" : workload->processes[process].name, end);
    if (column + length > width) {
        printf("\n ");
        column = 1;
    }
    printf(" [");
    if (process < 0)
        printf("idle");
    else
        print_name(workload, process, 0);
    printf("] %d", end);
    return column + length;
}

void print_sequence(const struct workload *workload, const struct schedule *schedule, int width) {
    int column = 3, time = 0, shown = schedule->segment_count;
    if (shown > MAXIMUM_SEQUENCE)
        shown = MAXIMUM_SEQUENCE;
    print_title("Sequence");
    printf(" (the numbers are the instants of the changes)\n  0");
    for (int i = 0; i < shown; i++) {
        const struct segment *segment = &schedule->segments[i];
        if (segment->start > time)
            column = print_step(workload, -1, segment->start, column, width);
        column = print_step(workload, segment->process, segment->end, column, width);
        time = segment->end;
    }
    if (shown < schedule->segment_count)
        printf("\n  ... and %d more", schedule->segment_count - shown);
    printf("\n");
}

// ---------------------------------------------------------------- the tables

void print_measures(const struct workload *workload, const struct schedule *schedule) {
    int width = name_width(workload);
    print_title("Processes");
    start_colour(BOLD);
    printf("\n%-*s  %7s  %5s  %8s  %5s  %6s  %7s  %10s  %8s\n", width, "process", "arrival", "burst",
           "priority", "start", "finish", "waiting", "turnaround", "response");
    end_colour();
    for (int i = 0; i < workload->count; i++) {
        const struct process *process = &workload->processes[i];
        const struct measures *measures = &schedule->measures[i];
        print_name(workload, i, width);
        printf("  %7d  %5d  %8d  %5d  %6d  %7d  %10d  %8d\n", process->arrival, process->burst,
               process->priority, measures->start, measures->finish, measures->waiting, measures->turnaround,
               measures->response);
    }
    struct summary summary = summarise(workload, schedule);
    start_colour(BOLD);
    printf("%-*s  %7s  %5s  %8s  %5s  %6s  %7.2f  %10.2f  %8.2f", width, "average", "", "", "", "", "",
           summary.waiting, summary.turnaround, summary.response);
    end_colour();
    printf("\n");
}

void print_cpu_summary(const struct workload *workload, const struct schedule *schedule) {
    struct summary summary = summarise(workload, schedule);
    print_title("CPU");
    printf("\nbusy for %.2f %% of the %d units of time, with %d context switch%s\n",
           100 * summary.utilisation, schedule->end, summary.switches, summary.switches == 1 ? "" : "es");
    printf("%.4f processes finished per unit of time; %.2f in the ready queue on average\n",
           summary.throughput, summary.queue_length);
}

void print_csv(const struct workload *workload, const struct schedule *schedule) {
    printf("process,arrival,burst,priority,start,finish,waiting,turnaround,response\n");
    for (int i = 0; i < workload->count; i++) {
        const struct process *process = &workload->processes[i];
        const struct measures *measures = &schedule->measures[i];
        printf("%s,%d,%d,%d,%d,%d,%d,%d,%d\n", process->name, process->arrival, process->burst,
               process->priority, measures->start, measures->finish, measures->waiting, measures->turnaround,
               measures->response);
    }
}

// ---------------------------------------------------------------- the simulation, instant by instant

static void explain_event(void *context, int time, enum event event, int process, bool first) {
    static const char *const texts[][2] = {[ARRIVES] = {"", " arrives"},
                                           [FINISHES] = {"", " finishes"},
                                           [QUANTUM_ENDS] = {"the quantum of ", " ends"},
                                           [LOSES_CPU] = {"", " loses the CPU"},
                                           [MOVES_UP] = {"", " moves up"}};
    if (first)
        printf("%6d  %s", time, texts[event][0]);
    else
        printf("; %s", texts[event][0]);
    print_name(context, process, 0);
    printf("%s", texts[event][1]);
}

static void explain_state(void *context, int running, const int *ready, int ready_count) {
    printf("\n        CPU: ");
    if (running < 0)
        printf("idle");
    else
        print_name(context, running, 0);
    printf("; ready queue:%s", ready_count == 0 ? " empty" : "");
    for (int i = 0; i < ready_count; i++) {
        printf(i == 0 ? " " : ", ");
        print_name(context, ready[i], 0);
    }
    printf("\n");
}

struct observer explain_to_terminal(struct workload *workload) {
    print_title("Instant by instant");
    printf(" (the first of the ready queue is the next choice)\n");
    return (struct observer){explain_event, explain_state, workload};
}

// ---------------------------------------------------------------- the comparison

#define COLUMN_COUNT 5

static double column_value(const struct summary *summary, int column) {
    const double values[COLUMN_COUNT] = {summary->waiting, summary->turnaround, summary->response,
                                         summary->longest_waiting, summary->switches};
    return values[column];
}

static double smallest_value(const struct comparison_row *rows, int count, int column) {
    double smallest = column_value(&rows[0].summary, column);
    for (int i = 1; i < count; i++)
        if (column_value(&rows[i].summary, column) < smallest)
            smallest = column_value(&rows[i].summary, column);
    return smallest;
}

static void print_comparison_row(const struct comparison_row *row, int label_width, const double *smallest) {
    printf("%-*s", label_width, row->label);
    for (int column = 0; column < COLUMN_COUNT; column++) {
        double value = column_value(&row->summary, column);
        bool best = value <= smallest[column];
        if (best)
            start_colour(GREEN);
        printf("  %12.*f%s", column < 3 ? 2 : 0, value, best ? "*" : column + 1 < COLUMN_COUNT ? " " : "");
        if (best)
            end_colour();
    }
    printf("\n");
}

void print_comparison(const struct comparison_row *rows, int count) {
    static const char *const titles[COLUMN_COUNT] = {"waiting", "turnaround", "response", "longest wait",
                                                     "switches"};
    double smallest[COLUMN_COUNT];
    int label_width = (int)strlen("policy");
    for (int i = 0; i < count; i++)
        if ((int)strlen(rows[i].label) > label_width)
            label_width = (int)strlen(rows[i].label);
    start_colour(BOLD);
    printf("\n%-*s", label_width, "policy");
    for (int column = 0; column < COLUMN_COUNT; column++) {
        smallest[column] = smallest_value(rows, count, column);
        printf("  %12s%s", titles[column], column + 1 < COLUMN_COUNT ? " " : "");
    }
    end_colour();
    printf("\n");
    for (int i = 0; i < count; i++)
        print_comparison_row(&rows[i], label_width, smallest);
    printf("\nAverages of the waiting, turnaround and response times; * marks the smallest of a column.\n");
}
