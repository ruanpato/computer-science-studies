// Unit tests of the workload reader, of the generator and of the simulator: schedules solved by hand, the
// rules for ties, a comparison with the simulator of reference.c, and properties that hold for every
// workload.
#include "../seeded_random.h"
#include "../support.h"
#include "reference.h"
#include <stdlib.h>
#include <string.h>

static int failures, groups_passed, groups_failed;

#define CHECK(condition) check((condition), #condition, __LINE__)

static void check(bool condition, const char *text, int line) {
    if (!condition && failures++ < 5)
        printf("        | line %d: %s\n", line, text);
}

static void end_group(const char *name) {
    printf("%s%s\n", failures == 0 ? "ok      " : "FAILED  ", name);
    if (failures == 0)
        groups_passed++;
    else
        groups_failed++;
    failures = 0;
}

// ---------------------------------------------------------------- helpers

static bool parse(const char *text, struct workload *workload, char *error, size_t error_size) {
    FILE *file = tmpfile();
    if (file == NULL) {
        perror("tmpfile");
        exit(EXIT_FAILURE);
    }
    fputs(text, file);
    rewind(file);
    bool read = read_workload(file, "test", workload, error, error_size);
    fclose(file);
    return read;
}

static struct workload parse_valid(const char *text) {
    struct workload workload;
    char error[256];
    if (!parse(text, &workload, error, sizeof error)) {
        printf("%s\n", error);
        exit(EXIT_FAILURE);
    }
    return workload;
}

static struct schedule schedule_with(const struct workload *workload, const char *policy, int quantum,
                                     int ageing) {
    struct parameters parameters = {find_policy(policy), quantum, ageing};
    struct schedule schedule;
    simulate(workload, &parameters, NULL, &schedule);
    return schedule;
}

// "a 0-2, b 2-5": who had the CPU, and when.
static void write_sequence(const struct workload *workload, const struct schedule *schedule, char *text,
                           size_t size) {
    size_t length = 0;
    text[0] = '\0';
    for (int i = 0; i < schedule->segment_count && length < size; i++) {
        const struct segment *segment = &schedule->segments[i];
        length += (size_t)snprintf(text + length, size - length, "%s%s %d-%d", i > 0 ? ", " : "",
                                   workload->processes[segment->process].name, segment->start, segment->end);
    }
}

static void expect_sequence(const struct workload *workload, const char *policy, int quantum, int ageing,
                            const char *expected) {
    char sequence[1024];
    struct schedule schedule = schedule_with(workload, policy, quantum, ageing);
    write_sequence(workload, &schedule, sequence, sizeof sequence);
    if (strcmp(sequence, expected) != 0 && failures++ < 5)
        printf("        | %s, expected: %s\n        | %s, got:      %s\n", policy, expected, policy,
               sequence);
    free_schedule(&schedule);
}

// ---------------------------------------------------------------- schedules solved by hand

static const char *const office_microwave = "lasagna 0 7 3\n"
                                            "noodles 2 4 2\n"
                                            "coffee  4 1 1\n"
                                            "popcorn 5 4 2\n"
                                            "fish    6 3 4\n";

// The times are in the order of the file. The turnaround of each process is its waiting time plus its burst.
struct solved_schedule {
    const char *policy;
    int quantum, ageing;
    const char *sequence;
    int waiting[5], response[5];
    double average_waiting, average_turnaround, average_response;
};

static const struct solved_schedule solved[] = {
    // The order of arrival.
    {"fcfs",
     1,
     1,
     "lasagna 0-7, noodles 7-11, coffee 11-12, popcorn 12-16, fish 16-19",
     {0, 5, 7, 7, 10},
     {0, 5, 7, 7, 10},
     5.8,
     9.6,
     5.8},
    // At 7 everybody else waits: coffee needs 1, fish 3, noodles and popcorn 4, and noodles arrived first.
    {"sjf",
     1,
     1,
     "lasagna 0-7, coffee 7-8, fish 8-11, noodles 11-15, popcorn 15-19",
     {0, 9, 3, 10, 2},
     {0, 9, 3, 10, 2},
     4.8,
     8.6,
     4.8},
    // At 2 noodles (4) beat what is missing of lasagna (5); at 4 coffee (1) beats noodles (2); at 5 noodles
    // (2)
    // return; at 7 fish (3) beats popcorn (4) and lasagna (5).
    {"srtf",
     1,
     1,
     "lasagna 0-2, noodles 2-4, coffee 4-5, noodles 5-7, fish 7-10, popcorn 10-14, lasagna 14-19",
     {12, 1, 0, 5, 1},
     {0, 0, 0, 5, 1},
     3.8,
     7.6,
     1.2},
    // At 7 everybody else waits: coffee has priority 1, noodles and popcorn 2, fish 4.
    {"priority",
     1,
     1,
     "lasagna 0-7, coffee 7-8, noodles 8-12, popcorn 12-16, fish 16-19",
     {0, 6, 3, 7, 10},
     {0, 6, 3, 7, 10},
     5.2,
     9.0,
     5.2},
    // At 5 popcorn arrives with the priority of noodles, which arrived first and go on.
    {"priority-preemptive",
     1,
     1,
     "lasagna 0-2, noodles 2-4, coffee 4-5, noodles 5-7, popcorn 7-11, lasagna 11-16, fish 16-19",
     {9, 1, 0, 2, 10},
     {0, 0, 0, 2, 10},
     4.4,
     8.2,
     2.4},
    // The queue before each choice: 2 noodles, lasagna; 4 lasagna, coffee, noodles; 6 coffee, noodles,
    // popcorn,
    // fish, lasagna. At 2, 4 and 6 somebody arrives as a quantum ends, or just before, and gets in line
    // first.
    {"rr",
     2,
     1,
     "lasagna 0-2, noodles 2-4, lasagna 4-6, coffee 6-7, noodles 7-9, popcorn 9-11, fish 11-13, "
     "lasagna 13-15, popcorn 15-17, fish 17-18, lasagna 18-19",
     {12, 3, 2, 8, 9},
     {0, 0, 2, 4, 5},
     6.8,
     10.6,
     2.2},
    // Queues 1 to 4. Lasagna waits in queue 3 from 2 to 6 and moves to queue 2, behind popcorn; it runs at 9
    // and
    // returns to queue 3 at 11. Fish waits in queue 4 from 6 to 10 and moves to queue 3, ahead of lasagna; it
    // runs at 13 and returns to queue 4 at 15, when lasagna moves up again.
    {"multilevel",
     2,
     4,
     "lasagna 0-2, noodles 2-4, coffee 4-5, noodles 5-7, popcorn 7-9, lasagna 9-11, popcorn 11-13, "
     "fish 13-15, lasagna 15-18, fish 18-19",
     {11, 1, 0, 4, 10},
     {0, 0, 0, 2, 7},
     5.2,
     9.0,
     1.8},
};

static bool is_close(double a, double b) {
    return a - b < 1e-9 && b - a < 1e-9;
}

static void check_solved_schedule(const struct workload *workload, const struct solved_schedule *expected) {
    struct schedule schedule = schedule_with(workload, expected->policy, expected->quantum, expected->ageing);
    for (int process = 0; process < workload->count; process++) {
        const struct measures *measures = &schedule.measures[process];
        CHECK(measures->waiting == expected->waiting[process]);
        CHECK(measures->response == expected->response[process]);
        CHECK(measures->turnaround == expected->waiting[process] + workload->processes[process].burst);
    }
    struct summary summary = summarise(workload, &schedule);
    CHECK(is_close(summary.waiting, expected->average_waiting));
    CHECK(is_close(summary.turnaround, expected->average_turnaround));
    CHECK(is_close(summary.response, expected->average_response));
    free_schedule(&schedule);
}

static void test_solved_schedules(void) {
    struct workload workload = parse_valid(office_microwave);
    CHECK((int)(sizeof solved / sizeof solved[0]) == policy_count); // one for every policy
    for (size_t i = 0; i < sizeof solved / sizeof solved[0]; i++) {
        expect_sequence(&workload, solved[i].policy, solved[i].quantum, solved[i].ageing, solved[i].sequence);
        check_solved_schedule(&workload, &solved[i]);
    }
    free_workload(&workload);
}

static void test_idle_cpu(void) {
    struct workload workload = parse_valid("owl 12 4\nraccoon 3 5\nvampire 13 2\nmoth 30 1\n");
    for (int i = 0; i < policy_count; i++)
        if (strcmp(policies[i].name, "srtf") == 0) // at 13 the owl needs 3 more and the vampire 2
            expect_sequence(&workload, "srtf", 9, 9,
                            "raccoon 3-8, owl 12-13, vampire 13-15, owl 15-18, moth 30-31");
        else
            expect_sequence(&workload, policies[i].name, 9, 9,
                            "raccoon 3-8, owl 12-16, vampire 16-18, moth 30-31");
    struct schedule schedule = schedule_with(&workload, "fcfs", 1, 1);
    struct summary summary = summarise(&workload, &schedule);
    CHECK(is_close(summary.utilisation, 12.0 / 31));
    CHECK(is_close(summary.throughput, 4.0 / 31));
    CHECK(is_close(summary.queue_length, 3.0 / 31)); // only the vampire waits, for 3
    CHECK(summary.longest_waiting == 3 && summary.switches == 3);
    free_schedule(&schedule);
    free_workload(&workload);
}

// ---------------------------------------------------------------- ties

static void test_ties(void) {
    // Everything equal: the order of the file, not the order of the names.
    struct workload workload = parse_valid("zebra 0 2 1\nant 0 2 1\nmole 0 2 1\n");
    for (int i = 0; i < policy_count; i++)
        expect_sequence(&workload, policies[i].name, 2, 9, "zebra 0-2, ant 2-4, mole 4-6");
    free_workload(&workload);
    // Equal bursts and priorities: the earlier arrival, although it comes later in the file. In srtf, "first"
    // needs 3 more at 1, as much as "early": a tie takes the CPU from nobody.
    workload = parse_valid("late 2 3 1\nearly 1 3 1\nfirst 0 4 1\n");
    for (int i = 0; i < policy_count; i++)
        if (!policies[i].uses_quantum)
            expect_sequence(&workload, policies[i].name, 1, 1, "first 0-4, early 4-7, late 7-10");
    free_workload(&workload);
}

static void expect_queue_order(const char *policy, int quantum, int ageing, const char *text,
                               const char *expected) {
    struct workload workload = parse_valid(text);
    expect_sequence(&workload, policy, quantum, ageing, expected);
    free_workload(&workload);
}

static void test_queue_order(void) {
    // "b" arrives at the instant in which the quantum of "a" ends, and gets in line first.
    expect_queue_order("rr", 2, 1, "a 0 4\nb 2 2\n", "a 0-2, b 2-4, a 4-6");
    expect_queue_order("multilevel", 2, 1, "a 0 4\nb 2 2\n", "a 0-2, b 2-4, a 4-6");
    // One unit later, "a" has already started its second quantum.
    expect_queue_order("rr", 2, 1, "a 0 4\nb 3 2\n", "a 0-4, b 4-6");
    // Two arrivals at that instant get in line in the order of the file.
    expect_queue_order("rr", 2, 1, "c 2 1\na 0 4\nb 2 1\n", "a 0-2, c 2-3, b 3-4, a 4-6");
    // At 2, "new" arrives, the quantum of "top" ends and "low" moves up: they get in line in that order.
    expect_queue_order("multilevel", 2, 2, "top 0 4 1\nlow 0 1 2\nnew 2 1 1\n",
                       "top 0-2, new 2-3, top 3-5, low 5-6");
    // A process that loses the CPU goes to the end of its queue, and will have a whole quantum again.
    expect_queue_order("multilevel", 3, 99, "a 0 4 2\nb 0 4 2\nurgent 1 1 1\n",
                       "a 0-1, urgent 1-2, b 2-5, a 5-8, b 8-9");
}

static void test_ageing(void) {
    const char *text = "old 0 2 3\ns1 0 4 1\ns2 3 4 1\ns3 7 4 1\ns4 11 4 1\n";
    expect_queue_order("priority-preemptive", 1, 1, text, "s1 0-4, s2 4-8, s3 8-12, s4 12-16, old 16-18");
    // "old" moves to queue 2 at 3 and to queue 1 at 6, before s3 arrives.
    expect_queue_order("multilevel", 4, 3, text, "s1 0-4, s2 4-8, old 8-10, s3 10-14, s4 14-18");
}

// ---------------------------------------------------------------- comparison and properties

static struct workload random_workload(uint64_t *state) {
    struct workload_recipe recipe;
    recipe.seed = next_random(state);
    recipe.count = 1 + random_below(state, 12);
    recipe.mean_gap = random_below(state, 6);
    recipe.mean_burst = 1 + random_below(state, 8);
    recipe.priorities = 1 + random_below(state, 4);
    struct workload workload;
    generate_workload(&recipe, &workload);
    // Shuffled, because the order of a file need not be the order of arrival.
    for (int i = workload.count - 1; i > 0; i--) {
        int other = random_below(state, i + 1);
        struct process process = workload.processes[i];
        workload.processes[i] = workload.processes[other];
        workload.processes[other] = process;
    }
    return workload;
}

static bool agrees_with_reference(const struct workload *workload, const struct parameters *parameters) {
    struct schedule schedule;
    int end;
    int *owners =
        simulate_by_ticks(workload, parameters->policy->name, parameters->quantum, parameters->ageing, &end);
    simulate(workload, parameters, NULL, &schedule);
    bool agrees = schedule.end == end;
    for (int i = 0, time = 0; agrees && i < schedule.segment_count; i++)
        for (; agrees && time < schedule.segments[i].end; time++)
            agrees = owners[time] == (time < schedule.segments[i].start ? -1 : schedule.segments[i].process);
    free(owners);
    free_schedule(&schedule);
    return agrees;
}

static void test_reference(void) {
    uint64_t state = 87;
    for (int round = 0; round < 2000; round++) {
        struct workload workload = random_workload(&state);
        struct parameters parameters = {NULL, 1 + random_below(&state, 6), 1 + random_below(&state, 12)};
        for (int i = 0; i < policy_count; i++) {
            parameters.policy = &policies[i];
            if (!agrees_with_reference(&workload, &parameters) && failures++ == 0) {
                printf("        | round %d: %s, quantum %d, ageing %d, on this workload:\n", round,
                       policies[i].name, parameters.quantum, parameters.ageing);
                write_workload(stdout, &workload);
            }
        }
        free_workload(&workload);
    }
}

static long long total_waiting(const struct workload *workload, const char *policy, int quantum) {
    struct schedule schedule = schedule_with(workload, policy, quantum, 10);
    long long total = 0;
    for (int i = 0; i < workload->count; i++)
        total += schedule.measures[i].waiting;
    free_schedule(&schedule);
    return total;
}

static void check_schedule(const struct workload *workload, const struct schedule *schedule) {
    int *ran = resize_array(NULL, (size_t)workload->count, sizeof *ran), time = 0;
    memset(ran, 0, (size_t)workload->count * sizeof *ran);
    for (int i = 0; i < schedule->segment_count; i++) {
        const struct segment *segment = &schedule->segments[i];
        CHECK(segment->start >= time && segment->end > segment->start);
        CHECK(segment->start >= workload->processes[segment->process].arrival);
        ran[segment->process] += segment->end - segment->start;
        time = segment->end;
    }
    for (int i = 0; i < workload->count; i++) {
        CHECK(ran[i] == workload->processes[i].burst);
        CHECK(schedule->measures[i].waiting >= schedule->measures[i].response);
    }
    free(ran);
}

static void test_properties(void) {
    uint64_t state = 2026;
    for (int round = 0; round < 500; round++) {
        struct workload workload = random_workload(&state);
        int quantum = 1 + random_below(&state, 6), end = 0;
        long long best = total_waiting(&workload, "srtf", 1);
        for (int i = 0; i < policy_count; i++) {
            struct schedule schedule = schedule_with(&workload, policies[i].name, quantum, 10);
            check_schedule(&workload, &schedule);
            CHECK(i == 0 || schedule.end == end); // no policy leaves the CPU idle with somebody waiting
            end = schedule.end;
            CHECK(best <= total_waiting(&workload, policies[i].name, quantum));
            free_schedule(&schedule);
        }
        free_workload(&workload);
    }
}

static bool same_schedule(const struct workload *workload, const char *a, const char *b, int quantum,
                          int ageing) {
    struct schedule left = schedule_with(workload, a, quantum, ageing);
    struct schedule right = schedule_with(workload, b, quantum, ageing);
    bool same = left.segment_count == right.segment_count;
    for (int i = 0; same && i < left.segment_count; i++)
        same = left.segments[i].process == right.segments[i].process &&
               left.segments[i].start == right.segments[i].start &&
               left.segments[i].end == right.segments[i].end;
    free_schedule(&left);
    free_schedule(&right);
    return same;
}

static void test_special_cases(void) {
    uint64_t state = 3;
    for (int round = 0; round < 500; round++) {
        struct workload workload = random_workload(&state);
        CHECK(same_schedule(&workload, "rr", "fcfs", MAXIMUM_TOTAL_BURST, 1));
        for (int i = 0; i < workload.count; i++)
            workload.processes[i].priority = 7;
        CHECK(same_schedule(&workload, "priority", "fcfs", 1, 1));
        CHECK(same_schedule(&workload, "priority-preemptive", "fcfs", 1, 1));
        CHECK(same_schedule(&workload, "multilevel", "rr", 1 + random_below(&state, 6), 1));
        for (int i = 0; i < workload.count; i++) {
            workload.processes[i].priority = workload.processes[i].burst;
            CHECK(workload.processes[i].priority <= MAXIMUM_PRIORITY);
        }
        CHECK(same_schedule(&workload, "priority", "sjf", 1, 1));
        free_workload(&workload);
    }
}

// The total waiting time when all the processes arrive at 0 and run in this order.
static int waiting_in_order(const struct workload *workload, const int *order) {
    int now = 0, waiting = 0;
    for (int i = 0; i < workload->count; i++) {
        waiting += now;
        now += workload->processes[order[i]].burst;
    }
    return waiting;
}

// The smallest waiting time of the orders that keep the first `fixed` processes where they are.
static int best_order(const struct workload *workload, int *order, int fixed) {
    if (fixed == workload->count)
        return waiting_in_order(workload, order);
    int best = -1;
    for (int i = fixed; i < workload->count; i++) {
        int chosen = order[i];
        order[i] = order[fixed];
        order[fixed] = chosen;
        int waiting = best_order(workload, order, fixed + 1);
        order[fixed] = order[i];
        order[i] = chosen;
        if (best < 0 || waiting < best)
            best = waiting;
    }
    return best;
}

static void test_shortest_first_is_best(void) {
    uint64_t state = 6;
    for (int round = 0; round < 100; round++) {
        struct workload_recipe recipe = {next_random(&state), 6, 0, 9, 1};
        struct workload workload;
        int order[6] = {0, 1, 2, 3, 4, 5};
        generate_workload(&recipe, &workload);
        CHECK(total_waiting(&workload, "sjf", 1) == best_order(&workload, order, 0));
        free_workload(&workload);
    }
}

// ---------------------------------------------------------------- the workload

static void test_reader(void) {
    struct workload workload =
        parse_valid("\n# comment\n  a\t3 5 2 # the rest is a comment\r\nB-2_x.y 0 1\nlast 9 9 99");
    CHECK(workload.count == 3);
    CHECK(strcmp(workload.processes[0].name, "a") == 0 && workload.processes[0].arrival == 3);
    CHECK(workload.processes[0].burst == 5 && workload.processes[0].priority == 2);
    CHECK(strcmp(workload.processes[1].name, "B-2_x.y") == 0 && workload.processes[1].priority == 0);
    CHECK(workload.processes[2].priority == 99);
    free_workload(&workload);
    const char *const wrong[] = {"",
                                 "# nothing\n",
                                 "a\n",
                                 "a 1\n",
                                 "a 1 2 3 4\n",
                                 "a -1 2\n",
                                 "a 1 0\n",
                                 "a 1.5 2\n",
                                 "a 1 2x\n",
                                 "a 1 2 100\n",
                                 "a 1 2\nb 1 2\na 3 4\n",
                                 "sixteen-letters- 1 2\n",
                                 "caf\xc3\xa9 1 2\n",
                                 "a 1000000001 1\n",
                                 "a 0 10000000\nb 0 1\n",
                                 "a 99999999999999999999 1\n"};
    for (size_t i = 0; i < sizeof wrong / sizeof wrong[0]; i++) {
        char error[256];
        CHECK(!parse(wrong[i], &workload, error, sizeof error));
        CHECK(strncmp(error, "test:", 5) == 0 && workload.processes == NULL);
    }
}

static void test_largest_times(void) {
    struct workload workload = parse_valid("a 1000000000 9999999 5\nb 1000000000 1 99\n");
    for (int i = 0; i < policy_count; i++) {
        struct schedule schedule =
            schedule_with(&workload, policies[i].name, MAXIMUM_TOTAL_BURST, MAXIMUM_TOTAL_BURST);
        CHECK(schedule.end == 1010000000);
        free_schedule(&schedule);
    }
    free_workload(&workload);
}

static void test_generator(void) {
    struct workload_recipe recipe = {5, 5000, 10, 8, 3};
    struct workload first, second;
    generate_workload(&recipe, &first);
    generate_workload(&recipe, &second);
    long long bursts = 0;
    for (int i = 0; i < recipe.count; i++) {
        const struct process *a = &first.processes[i], *b = &second.processes[i];
        CHECK(strcmp(a->name, b->name) == 0 && a->arrival == b->arrival && a->burst == b->burst);
        CHECK(a->burst >= 1 && a->priority >= 1 && a->priority <= 3 && a->priority == b->priority);
        bursts += a->burst;
    }
    // With 5000 draws, 5 % of either mean is more than three standard errors.
    double gap = (double)first.processes[recipe.count - 1].arrival / (recipe.count - 1);
    double burst = (double)bursts / recipe.count;
    CHECK(gap > 9.5 && gap < 10.5);
    CHECK(burst > 7.6 && burst < 8.4);
    free_workload(&second);
    recipe.seed = 6;
    generate_workload(&recipe, &second);
    CHECK(first.processes[recipe.count - 1].arrival != second.processes[recipe.count - 1].arrival);
    free_workload(&first);
    free_workload(&second);
}

int main(void) {
    test_solved_schedules();
    end_group("the office microwave, solved by hand for every policy: sequence, times and averages");
    test_idle_cpu();
    end_group("the CPU is idle when nobody is ready, and utilisation and queue length count that time");
    test_ties();
    end_group("ties go to the earlier arrival, then to the order of the file, and never take the CPU");
    test_queue_order();
    end_group("at one instant, arrivals get in line first, then who leaves the CPU, then who moves up");
    test_ageing();
    end_group("ageing gives the CPU to a process that a stream of urgent ones would hold back");
    test_reference();
    end_group("every policy agrees, unit by unit, with the simulator of ticks on 2000 random workloads");
    test_properties();
    end_group("each process gets its burst, the CPU never rests with work to do, and srtf waits the least");
    test_special_cases();
    end_group("round-robin with a long quantum is fcfs, and priorities equal to the bursts are sjf");
    test_shortest_first_is_best();
    end_group("sjf has the smallest waiting time of the 720 orders of six processes that arrive together");
    test_reader();
    end_group("the reader takes comments, tabs and CRLF, and refuses sixteen wrong files");
    test_largest_times();
    end_group("the largest times a file may have do not overflow");
    test_generator();
    end_group("the generator repeats itself with the same seed and has the means it was asked for");
    printf("%d groups passed, %d failed.\n", groups_passed, groups_failed);
    return groups_failed == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
