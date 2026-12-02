// The command line of the CPU scheduling simulator. `schedule help` lists the commands and the options.
#include "report.h"
#include "support.h"
#include <stdlib.h>
#include <string.h>
#define USAGE_ERROR 2
#define MAXIMUM_SEED 999999999

enum command { RUN = 1, COMPARE = 2, QUANTA = 4, GENERATE = 8 };

struct options {
    enum command command;
    const char *workload; // the name of a file, or "-" for standard input
    struct parameters parameters;
    struct workload_recipe recipe;
    int seed, width;
    bool csv, explain;
};

// ---------------------------------------------------------------- help and errors

static void print_help(void) {
    printf("A simulator of CPU scheduling.\n\n"
           "  schedule run WORKLOAD       one policy: the Gantt chart and the times of each process\n"
           "  schedule compare WORKLOAD   every policy on the same workload, in one table\n"
           "  schedule quanta WORKLOAD    round-robin with a longer and longer quantum, against FCFS\n"
           "  schedule generate           write a random workload that depends only on the seed\n"
           "  schedule help               this text\n\n"
           "WORKLOAD is a file with one process per line, 'name arrival burst [priority]', or - for\n"
           "standard input. Times are whole numbers, and priority 0 is the most urgent.\n\n"
           "Policies, for run --policy NAME (fcfs when there is none), and what each one runs next:\n");
    for (int i = 0; i < policy_count; i++)
        printf("  %-20s %s\n", policies[i].name, policies[i].rule);
    printf("\nOptions, with the default in parentheses:\n"
           "  --quantum N       run and compare: the quantum of rr and multilevel (4)\n"
           "  --ageing N        run and compare: the wait after which multilevel moves a process up (10)\n"
           "  --explain         run: what happens at each instant, with the ready queue\n"
           "  --csv             run: only the times of each process, as comma-separated values\n"
           "  --width N         run: the columns of the chart (72)\n"
           "  --seed N          generate: the seed (1)\n"
           "  --count N         generate: the number of processes (8)\n"
           "  --mean-gap N      generate: the mean time between arrivals (4)\n"
           "  --mean-burst N    generate: the mean burst (5)\n"
           "  --priorities N    generate: the priorities go from 1 to N (3)\n"
           "  --no-color        no colours; the NO_COLOR variable does the same\n");
}

static int usage_error(const char *problem, const char *detail) {
    fprintf(stderr, "error: %s%s%s\nTry: schedule help\n", problem, detail != NULL ? ": " : "",
            detail != NULL ? detail : "");
    return USAGE_ERROR;
}

// ---------------------------------------------------------------- options

struct number_option {
    const char *name;
    int commands; // the ones that take the option
    int minimum, maximum;
    int *number;
};

static bool read_command(const char *text, enum command *command) {
    static const struct {
        const char *name;
        enum command command;
    } commands[] = {{"run", RUN}, {"compare", COMPARE}, {"quanta", QUANTA}, {"generate", GENERATE}};
    for (size_t i = 0; i < sizeof commands / sizeof commands[0]; i++)
        if (strcmp(commands[i].name, text) == 0) {
            *command = commands[i].command;
            return true;
        }
    return false;
}

// This function and the next ones return 0, or the status the program ends with.
static int read_number_option(struct options *options, const char *name, const char *value) {
    const struct number_option number_options[] = {
        {"--quantum", RUN | COMPARE, 1, MAXIMUM_TOTAL_BURST, &options->parameters.quantum},
        {"--ageing", RUN | COMPARE, 1, MAXIMUM_TOTAL_BURST, &options->parameters.ageing},
        {"--width", RUN, 20, 500, &options->width},
        {"--seed", GENERATE, 0, MAXIMUM_SEED, &options->seed},
        {"--count", GENERATE, 1, MAXIMUM_PROCESSES, &options->recipe.count},
        {"--mean-gap", GENERATE, 0, 500, &options->recipe.mean_gap},
        {"--mean-burst", GENERATE, 1, 500, &options->recipe.mean_burst},
        {"--priorities", GENERATE, 1, MAXIMUM_PRIORITY, &options->recipe.priorities},
    };
    char problem[128];
    for (size_t i = 0; i < sizeof number_options / sizeof number_options[0]; i++) {
        const struct number_option *option = &number_options[i];
        if (strcmp(option->name, name) != 0)
            continue;
        if ((option->commands & (int)options->command) == 0)
            break;
        if (value != NULL && parse_number(value, option->minimum, option->maximum, option->number))
            return 0;
        snprintf(problem, sizeof problem, "%s needs a whole number from %d to %d", name, option->minimum,
                 option->maximum);
        return usage_error(problem, value != NULL ? value : "it has none");
    }
    return usage_error("this command does not take the option", name);
}

static int read_policy_option(struct options *options, const char *name) {
    options->parameters.policy = name != NULL ? find_policy(name) : NULL;
    if (options->parameters.policy != NULL)
        return 0;
    char names[256] = "";
    for (int i = 0; i < policy_count; i++) {
        strcat(names, i == 0 ? "" : ", ");
        strcat(names, policies[i].name);
    }
    return usage_error("--policy needs one of these", names);
}

static int read_options(int argc, char **argv, struct options *options) {
    if (!read_command(argv[1], &options->command))
        return usage_error("no such command", argv[1]);
    for (int i = 2; i < argc; i++) {
        const char *value = i + 1 < argc ? argv[i + 1] : NULL;
        int status = 0;
        if (strcmp(argv[i], "--no-color") == 0) {
            turn_colours_off();
        } else if (options->command == RUN && strcmp(argv[i], "--explain") == 0) {
            options->explain = true;
        } else if (options->command == RUN && strcmp(argv[i], "--csv") == 0) {
            options->csv = true;
        } else if (options->command == RUN && strcmp(argv[i], "--policy") == 0) {
            status = read_policy_option(options, value);
            i++;
        } else if (strncmp(argv[i], "--", 2) == 0) {
            status = read_number_option(options, argv[i], value);
            i++;
        } else if (options->workload == NULL && options->command != GENERATE) {
            options->workload = argv[i];
        } else {
            status = usage_error("one argument too many", argv[i]);
        }
        if (status != 0)
            return status;
    }
    if (options->workload == NULL && options->command != GENERATE)
        return usage_error("this command needs a workload file, or - for standard input", NULL);
    return 0;
}

// ---------------------------------------------------------------- commands

static void describe_parameters(const struct parameters *parameters, char *text, size_t size) {
    const struct policy *policy = parameters->policy;
    int length = snprintf(text, size, "%s", policy->name);
    if (policy->uses_quantum)
        length += snprintf(text + length, size - (size_t)length, ", quantum %d", parameters->quantum);
    if (policy->uses_ageing)
        snprintf(text + length, size - (size_t)length, ", ageing %d", parameters->ageing);
}

static void print_workload_line(const char *name, const struct workload *workload) {
    printf("Workload: %s, %d process%s\n", strcmp(name, "-") == 0 ? "standard input" : name, workload->count,
           workload->count == 1 ? "" : "es");
}

static void print_report(const struct options *options, const struct workload *workload,
                         const struct schedule *schedule) {
    if (workload->count <= MAXIMUM_ROWS) {
        print_chart(workload, schedule, options->width);
        print_sequence(workload, schedule, options->width);
        print_measures(workload, schedule);
    } else {
        struct summary summary = summarise(workload, schedule);
        printf("\nThere is a chart and a table of up to %d processes; --csv prints the times of all.\n",
               MAXIMUM_ROWS);
        printf("On average: waiting %.2f, turnaround %.2f, response %.2f.\n", summary.waiting,
               summary.turnaround, summary.response);
    }
    print_cpu_summary(workload, schedule);
}

static void run(const struct options *options, struct workload *workload) {
    struct schedule schedule;
    struct observer observer;
    char description[64];
    if (!options->csv) {
        describe_parameters(&options->parameters, description, sizeof description);
        print_workload_line(options->workload, workload);
        printf("Policy: %s (%s)\n", options->parameters.policy->title, description);
    }
    if (options->explain && !options->csv)
        observer = explain_to_terminal(workload);
    simulate(workload, &options->parameters, options->explain && !options->csv ? &observer : NULL, &schedule);
    if (options->csv)
        print_csv(workload, &schedule);
    else
        print_report(options, workload, &schedule);
    free_schedule(&schedule);
}

static struct comparison_row measure_policy(const struct workload *workload,
                                            const struct parameters *parameters) {
    struct comparison_row row;
    struct schedule schedule;
    describe_parameters(parameters, row.label, sizeof row.label);
    simulate(workload, parameters, NULL, &schedule);
    row.summary = summarise(workload, &schedule);
    free_schedule(&schedule);
    return row;
}

static void compare_policies(const struct options *options, const struct workload *workload) {
    struct comparison_row *rows = resize_array(NULL, (size_t)policy_count, sizeof *rows);
    struct parameters parameters = options->parameters;
    for (int i = 0; i < policy_count; i++) {
        parameters.policy = &policies[i];
        rows[i] = measure_policy(workload, &parameters);
    }
    print_workload_line(options->workload, workload);
    print_comparison(rows, policy_count);
    free(rows);
}

// The quantum doubles until it is as long as the longest burst: from there on, no quantum ends first.
static void compare_quanta(const struct options *options, const struct workload *workload) {
    struct comparison_row rows[32]; // the longest burst is below 2 to the power of 24
    struct parameters parameters = {find_policy("rr"), 1, 1};
    int count = 0, longest = 1;
    for (int i = 0; i < workload->count; i++)
        if (workload->processes[i].burst > longest)
            longest = workload->processes[i].burst;
    for (; parameters.quantum < longest; parameters.quantum *= 2)
        rows[count++] = measure_policy(workload, &parameters);
    rows[count++] = measure_policy(workload, &parameters);
    parameters.policy = find_policy("fcfs");
    rows[count++] = measure_policy(workload, &parameters);
    print_workload_line(options->workload, workload);
    print_comparison(rows, count);
}

static void generate(const struct options *options) {
    struct workload workload;
    const struct workload_recipe *recipe = &options->recipe;
    generate_workload(recipe, &workload);
    printf("# schedule generate --seed %d --count %d --mean-gap %d --mean-burst %d --priorities %d\n",
           options->seed, recipe->count, recipe->mean_gap, recipe->mean_burst, recipe->priorities);
    write_workload(stdout, &workload);
    free_workload(&workload);
}

static bool load_workload(const char *name, struct workload *workload) {
    bool standard_input = strcmp(name, "-") == 0;
    FILE *file = standard_input ? stdin : fopen(name, "r");
    if (file == NULL) {
        fprintf(stderr, "error: %s could not be opened; the sample workloads are in workloads/\n", name);
        return false;
    }
    char error[512];
    bool read = read_workload(file, standard_input ? "standard input" : name, workload, error, sizeof error);
    if (!read)
        fprintf(stderr, "error: %s\n", error);
    if (!standard_input)
        fclose(file);
    return read;
}

int main(int argc, char **argv) {
    struct options options = {
        .parameters = {find_policy("fcfs"), 4, 10}, .recipe = {0, 8, 4, 5, 3}, .seed = 1, .width = 72};
    detect_colours();
    if (argc < 2 || strcmp(argv[1], "help") == 0 || strcmp(argv[1], "--help") == 0 ||
        strcmp(argv[1], "-h") == 0) {
        print_help();
        return EXIT_SUCCESS;
    }
    int status = read_options(argc, argv, &options);
    if (status != 0)
        return status;
    options.recipe.seed = (uint64_t)options.seed;
    if (options.command == GENERATE) {
        generate(&options);
        return EXIT_SUCCESS;
    }
    struct workload workload;
    if (!load_workload(options.workload, &workload))
        return EXIT_FAILURE;
    if (options.command == RUN)
        run(&options, &workload);
    else if (options.command == COMPARE)
        compare_policies(&options, &workload);
    else
        compare_quanta(&options, &workload);
    free_workload(&workload);
    return EXIT_SUCCESS;
}
