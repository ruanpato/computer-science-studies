// The command line of the page replacement simulator. `paging help` lists the commands and the options.
#include "../cpu-scheduling/support.h"
#include "report.h"
#include <stdlib.h>
#include <string.h>
#define MAXIMUM_SEED 999999999
#define SWEEP_ROWS 16   // how many rows a table has, more or less, when there is no --step
#define SWEEP_FRAMES 64 // the largest number of frames when there is no --max-frames

enum command { RUN = 1, TABLE = 2, PLOT = 4, WORKING_SET = 8, GENERATE = 16 };
#define READS_A_STRING (RUN | TABLE | PLOT | WORKING_SET)

struct options {
    enum command command;
    const char *string; // the name of a file, or "-" for standard input
    const struct policy *policy;
    int frames;
    bool verbose;
    int min_frames;
    int max_frames, step; // 0 when they were not given
    int page_size;        // 0 for a file of page numbers
    int seed;
    struct locality_model model;
};

// ---------------------------------------------------------------- help and errors

static void print_help(void) {
    printf(
        "A simulator of demand paging and page replacement.\n\n"
        "  paging run STRING           one policy and one number of frames: the page faults\n"
        "  paging table STRING         the faults and the fault rate of every policy, for each number of "
        "frames\n"
        "  paging plot STRING          the same fault rates as a plot\n"
        "  paging working-set STRING   a memory that keeps the pages of the last references, however many\n"
        "  paging generate             write a random string with locality that depends only on the seed\n"
        "  paging help                 this text\n\n"
        "STRING is a file with the numbers of the pages, in the order of the references, or - for standard\n"
        "input. With --page-size it is a trace of memory accesses, 'I|R|W address [size]' in each line.\n\n"
        "Policies, for run --policy NAME (lru when there is none), and which page leaves:\n");
    for (int i = 0; i < policy_count; i++)
        printf("  %-8s %s\n", policies[i].name, policies[i].rule);
    printf("\nOptions, with the default in parentheses:\n"
           "  --frames N        run: the number of frames (3)\n"
           "  --verbose         run: the contents of the frames after each reference, for up to %d frames\n"
           "  --min-frames N    table and plot: the first number of frames (1)\n"
           "  --max-frames N    table and plot: the last number of frames (one for each page, up to %d)\n"
           "  --step N          table and plot: from one number of frames to the next (about %d rows)\n"
           "  --page-size N     all but generate: STRING is a trace, and a page has N bytes, a power of two\n"
           "  --seed N          generate: the seed (1)\n"
           "  --count N         generate: the number of references (200)\n"
           "  --pages N         generate: the pages of the process (20)\n"
           "  --locality N      generate: the neighbouring pages it uses at a time (4)\n"
           "  --stay N          generate: the mean number of references before it moves to others (40)\n"
           "  --strays N        generate: the percentage of references to any page (5)\n"
           "  --no-color        no colours; the NO_COLOR variable does the same\n",
           MAXIMUM_VERBOSE_FRAMES, SWEEP_FRAMES, SWEEP_ROWS);
}

static int wrong_usage(const char *problem, const char *detail) {
    return usage_error("paging", problem, detail);
}

// ---------------------------------------------------------------- options

static bool read_command(const char *text, enum command *command) {
    static const struct {
        const char *name;
        enum command command;
    } commands[] = {
        {"run", RUN}, {"table", TABLE}, {"plot", PLOT}, {"working-set", WORKING_SET}, {"generate", GENERATE}};
    for (size_t i = 0; i < sizeof commands / sizeof commands[0]; i++)
        if (strcmp(commands[i].name, text) == 0) {
            *command = commands[i].command;
            return true;
        }
    return false;
}

// This function and the next ones return 0, or the status the program ends with.
static int read_number(struct options *options, const char *name, const char *value) {
    struct locality_model *model = &options->model;
    const struct number_option number_options[] = {
        {"--frames", RUN, 1, MAXIMUM_FRAMES, &options->frames},
        {"--min-frames", TABLE | PLOT, 1, MAXIMUM_FRAMES, &options->min_frames},
        {"--max-frames", TABLE | PLOT, 1, MAXIMUM_FRAMES, &options->max_frames},
        {"--step", TABLE | PLOT, 1, MAXIMUM_FRAMES, &options->step},
        {"--page-size", READS_A_STRING, 16, 1 << 22, &options->page_size},
        {"--seed", GENERATE, 0, MAXIMUM_SEED, &options->seed},
        {"--count", GENERATE, 1, MAXIMUM_REFERENCES, &model->count},
        {"--pages", GENERATE, 1, MAXIMUM_REFERENCES, &model->pages},
        {"--locality", GENERATE, 1, MAXIMUM_REFERENCES, &model->locality},
        {"--stay", GENERATE, 1, MAXIMUM_REFERENCES, &model->stay},
        {"--strays", GENERATE, 0, 100, &model->strays},
    };
    return read_number_option("paging", number_options, sizeof number_options / sizeof number_options[0],
                              options->command, name, value);
}

static int read_policy_option(struct options *options, const char *name) {
    options->policy = name != NULL ? find_policy(name) : NULL;
    if (options->policy != NULL)
        return 0;
    char names[128] = "";
    for (int i = 0; i < policy_count; i++) {
        strcat(names, i == 0 ? "" : ", ");
        strcat(names, policies[i].name);
    }
    return wrong_usage("--policy needs one of these", names);
}

// What each option accepts by itself may still not go together.
static int check_options(const struct options *options) {
    if (options->string == NULL && options->command != GENERATE)
        return wrong_usage("this command needs a file of references, or - for standard input", NULL);
    if (options->verbose && options->frames > MAXIMUM_VERBOSE_FRAMES)
        return wrong_usage("too many frames for --verbose", "use --frames 16 or fewer");
    if ((options->page_size & (options->page_size - 1)) != 0)
        return wrong_usage("--page-size needs a power of two", "such as 256 or 4096");
    if (options->max_frames > 0 && options->min_frames > options->max_frames)
        return wrong_usage("--min-frames cannot be larger than --max-frames", NULL);
    if (options->model.locality > options->model.pages)
        return wrong_usage("--locality cannot be larger than --pages", NULL);
    return 0;
}

static int read_options(int argc, char **argv, struct options *options) {
    if (!read_command(argv[1], &options->command))
        return wrong_usage("no such command", argv[1]);
    for (int i = 2; i < argc; i++) {
        const char *value = i + 1 < argc ? argv[i + 1] : NULL;
        int status = 0;
        if (strcmp(argv[i], "--no-color") == 0) {
            turn_colours_off();
        } else if (options->command == RUN && strcmp(argv[i], "--verbose") == 0) {
            options->verbose = true;
        } else if (options->command == RUN && strcmp(argv[i], "--policy") == 0) {
            status = read_policy_option(options, value);
            i++;
        } else if (strncmp(argv[i], "--", 2) == 0) {
            status = read_number(options, argv[i], value);
            i++;
        } else if (options->string == NULL && options->command != GENERATE) {
            options->string = argv[i];
        } else {
            status = wrong_usage("one argument too many", argv[i]);
        }
        if (status != 0)
            return status;
    }
    return check_options(options);
}

// ---------------------------------------------------------------- commands

static void print_string_line(const struct options *options, const struct reference_string *string) {
    printf("References: %s, %d to %d page%s",
           strcmp(options->string, "-") == 0 ? "standard input" : options->string, string->count,
           string->distinct, string->distinct == 1 ? "" : "s");
    if (options->page_size > 0)
        printf(" of %d bytes", options->page_size);
    printf("\n");
}

static void run(const struct options *options, const struct reference_string *string) {
    struct verbose_trace trace;
    struct observer observer;
    printf("Policy: %s (%s), %d frame%s\n", options->policy->title, options->policy->name, options->frames,
           options->frames == 1 ? "" : "s");
    if (options->verbose)
        observer = show_each_reference(&trace, string, options->policy, options->frames);
    print_faults(string,
                 count_faults(string, options->policy, options->frames, options->verbose ? &observer : NULL));
}

static void sweep(const struct options *options, const struct reference_string *string) {
    int max_frames = options->max_frames, step = options->step;
    if (max_frames == 0)
        max_frames = string->distinct < SWEEP_FRAMES ? string->distinct : SWEEP_FRAMES;
    if (max_frames < options->min_frames)
        max_frames = options->min_frames;
    if (step == 0)
        step = (max_frames - options->min_frames) / SWEEP_ROWS + 1;
    struct sweep sweep = sweep_frames(string, options->min_frames, max_frames, step);
    if (options->command == TABLE)
        print_sweep(string, &sweep);
    else
        plot_sweep(string, &sweep);
    free_sweep(&sweep);
}

static void generate(const struct options *options) {
    struct reference_string string;
    const struct locality_model *model = &options->model;
    generate_references(model, &string);
    printf("# paging generate --seed %d --count %d --pages %d --locality %d --stay %d --strays %d\n",
           options->seed, model->count, model->pages, model->locality, model->stay, model->strays);
    write_references(stdout, &string);
    free_references(&string);
}

static bool load_references(const struct options *options, struct reference_string *string) {
    bool standard_input = strcmp(options->string, "-") == 0;
    const char *name = standard_input ? "standard input" : options->string;
    FILE *file = standard_input ? stdin : fopen(options->string, "r");
    if (file == NULL) {
        fprintf(stderr, "error: %s could not be opened; the sample strings are in strings/\n", name);
        return false;
    }
    char error[512];
    bool read = options->page_size > 0
                    ? read_trace(file, name, options->page_size, string, error, sizeof error)
                    : read_pages(file, name, string, error, sizeof error);
    if (!read)
        fprintf(stderr, "error: %s\n", error);
    if (!standard_input)
        fclose(file);
    return read;
}

int main(int argc, char **argv) {
    struct options options = {.policy = find_policy("lru"),
                              .frames = 3,
                              .min_frames = 1,
                              .seed = 1,
                              .model = {0, 200, 20, 4, 40, 5}};
    detect_colours();
    if (argc < 2 || strcmp(argv[1], "help") == 0 || strcmp(argv[1], "--help") == 0 ||
        strcmp(argv[1], "-h") == 0) {
        print_help();
        return EXIT_SUCCESS;
    }
    int status = read_options(argc, argv, &options);
    if (status != 0)
        return status;
    options.model.seed = (uint64_t)options.seed;
    if (options.command == GENERATE) {
        generate(&options);
        return EXIT_SUCCESS;
    }
    struct reference_string string;
    if (!load_references(&options, &string))
        return EXIT_FAILURE;
    print_string_line(&options, &string);
    if (options.command == RUN)
        run(&options, &string);
    else if (options.command == WORKING_SET)
        print_working_sets(&string);
    else
        sweep(&options, &string);
    free_references(&string);
    return EXIT_SUCCESS;
}
