// Unit tests of the policies, of the working set, of the two readers and of the generator: strings solved by
// hand, a comparison with the second versions of reference.c, and properties that hold for every string.
#include "../../cpu-scheduling/seeded_random.h"
#include "../../cpu-scheduling/support.h"
#include "../memory.h"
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

// Reads the text as a trace when there is a page size, and as page numbers when it is 0.
static bool parse(const char *text, int page_size, struct reference_string *string, char *error,
                  size_t error_size) {
    FILE *file = tmpfile();
    if (file == NULL) {
        perror("tmpfile");
        exit(EXIT_FAILURE);
    }
    fputs(text, file);
    rewind(file);
    bool read = page_size > 0 ? read_trace(file, "test", page_size, string, error, error_size)
                              : read_pages(file, "test", string, error, error_size);
    fclose(file);
    return read;
}

static struct reference_string parse_valid(const char *text, int page_size) {
    struct reference_string string;
    char error[256];
    if (!parse(text, page_size, &string, error, sizeof error)) {
        printf("%s\n", error);
        exit(EXIT_FAILURE);
    }
    return string;
}

static int faults_of(const struct reference_string *string, const char *policy, int frames) {
    return count_faults(string, find_policy(policy), frames, NULL);
}

// Strings of up to 60 references to up to 12 pages, some with locality and some without.
static struct reference_string random_string(uint64_t *state) {
    struct locality_model model;
    model.seed = next_random(state);
    model.count = 1 + random_below(state, 60);
    model.pages = 1 + random_below(state, 12);
    model.locality = 1 + random_below(state, model.pages);
    model.stay = 1 + random_below(state, 30);
    model.strays = random_below(state, 60);
    struct reference_string string;
    generate_references(&model, &string);
    return string;
}

// ---------------------------------------------------------------- strings solved by hand

struct script {
    char text[512];
    size_t length;
};

// "3+ 1 2-4": page 3 goes to a free frame, page 1 is a hit, and page 2 takes the place of page 4.
static void write_step(void *context, const struct memory *memory, const struct step *step) {
    struct script *script = context;
    size_t space = sizeof script->text - script->length;
    const char *separator = script->length > 0 ? " " : "";
    int page = memory->string->pages[memory->now], written;
    if (step->evicted >= 0)
        written = snprintf(script->text + script->length, space, "%s%d-%d", separator, page, step->evicted);
    else
        written =
            snprintf(script->text + script->length, space, "%s%d%s", separator, page, step->fault ? "+" : "");
    if ((size_t)written < space)
        script->length += (size_t)written;
}

static void expect_steps(const struct reference_string *string, const char *policy, int frames,
                         const char *expected, int faults) {
    struct script script = {"", 0};
    struct observer observer = {write_step, &script};
    CHECK(count_faults(string, find_policy(policy), frames, &observer) == faults);
    if (strcmp(script.text, expected) != 0 && failures++ < 5)
        printf("        | %s, expected: %s\n        | %s, got:      %s\n", policy, expected, policy,
               script.text);
}

static void test_cookbook(void) {
    struct reference_string cookbook = parse_valid("3 1 4 1 2 1 5 1 3 2 5 2", 0);
    // The pages leave in the order in which they came: 3, 1, 4, 2, 5, 1. Page 1 leaves although it is in use.
    expect_steps(&cookbook, "fifo", 3, "3+ 1+ 4+ 1 2-3 1 5-1 1-4 3-2 2-5 5-1 2", 9);
    // At reference 5 the last uses are 3 at 1, 1 at 4 and 4 at 3; at 7, 2 at 5, 1 at 6 and 4 at 3; at 9, 2 at
    // 5, 1 at 8 and 5 at 7; at 10, 3 at 9, 1 at 8 and 5 at 7; at 11, 3 at 9, 1 at 8 and 2 at 10.
    expect_steps(&cookbook, "lru", 3, "3+ 1+ 4+ 1 2-3 1 5-4 1 3-2 2-5 5-1 2", 8);
    // At 5 the next uses are 3 at 9, 1 at 6 and 4 never; at 7, 3 at 9, 1 at 8 and 2 at 10; at 10 neither 3
    // nor 1 is used again, and 3 is in the first frame.
    expect_steps(&cookbook, "optimal", 3, "3+ 1+ 4+ 1 2-4 1 5-2 1 3 2-3 5 2", 6);
    // At 5 all the bits are set, so the hand clears them, comes back to 3 and stops. At 7 it clears the bit
    // of 1, which was used at 6, and stops at 4. At 9 it clears 2, 1 and 5 and stops at 2. At 10 the bit of 1
    // is still clear.
    expect_steps(&cookbook, "clock", 3, "3+ 1+ 4+ 1 2-3 1 5-4 1 3-2 2-1 5 2", 7);
    free_references(&cookbook);
}

static void test_belady(void) {
    struct reference_string string = parse_valid("1 2 3 4 1 2 5 1 2 3 4 5", 0);
    // With three frames, 1 2 3 4 1 2 5 fault, 1 and 2 are hits, 3 and 4 fault and 5 is a hit.
    expect_steps(&string, "fifo", 3, "1+ 2+ 3+ 4-1 1-2 2-3 5-4 1 2 3-1 4-2 5", 9);
    // With four, 1 and 2 are hits earlier, and then every page leaves right before it is needed.
    expect_steps(&string, "fifo", 4, "1+ 2+ 3+ 4+ 1 2 5-1 1-2 2-3 3-4 4-5 5-1", 10);
    CHECK(faults_of(&string, "lru", 3) == 10 && faults_of(&string, "lru", 4) == 8);
    CHECK(faults_of(&string, "optimal", 3) == 7 && faults_of(&string, "optimal", 4) == 6);
    free_references(&string);
}

static void test_loop(void) {
    struct reference_string loop = parse_valid("1 2 3 4 5 1 2 3 4 5 1 2 3 4 5", 0);
    for (int frames = 1; frames <= 4; frames++) {
        CHECK(faults_of(&loop, "fifo", frames) == 15);
        CHECK(faults_of(&loop, "lru", frames) == 15);
        CHECK(faults_of(&loop, "clock", frames) == 15);
    }
    // The optimal policy throws away the page just used, which is the farthest one in a loop. At 13 neither 1
    // nor 2 is used again, and 1 is in the first frame.
    expect_steps(&loop, "optimal", 4, "1+ 2+ 3+ 4+ 5-4 1 2 3 4-3 5 1 2 3-1 4 5", 7);
    free_references(&loop);
}

// ---------------------------------------------------------------- comparison and properties

static void test_second_versions(void) {
    uint64_t state = 88;
    for (int round = 0; round < 2000; round++) {
        struct reference_string string = random_string(&state);
        for (int frames = 1; frames <= string.distinct + 1; frames++) {
            for (int i = 0; i < policy_count; i++)
                CHECK(count_faults(&string, &policies[i], frames, NULL) ==
                      count_faults_with_lists(&string, policies[i].name, frames));
            CHECK(faults_of(&string, "lru", frames) == count_faults_by_distance(&string, frames));
        }
        free_references(&string);
    }
}

static void test_optimal(void) {
    uint64_t state = 1966;
    for (int round = 0; round < 2000; round++) {
        struct reference_string string = random_string(&state);
        for (int frames = 1; frames <= string.distinct + 1; frames++)
            for (int i = 0; i < policy_count; i++)
                CHECK(faults_of(&string, "optimal", frames) <=
                      count_faults(&string, &policies[i], frames, NULL));
        free_references(&string);
    }
    for (int round = 0; round < 500; round++) {
        struct locality_model model = {next_random(&state), 12, 6, 6, 100, 0};
        struct reference_string string;
        generate_references(&model, &string);
        for (int frames = 1; frames <= 4; frames++)
            CHECK(faults_of(&string, "optimal", frames) == count_fewest_faults(&string, frames));
        free_references(&string);
    }
}

static void test_more_frames(void) {
    uint64_t state = 1970;
    int fifo_anomalies = 0, clock_anomalies = 0;
    for (int round = 0; round < 5000; round++) {
        struct reference_string string = random_string(&state);
        for (int frames = 1; frames <= string.distinct; frames++) {
            CHECK(faults_of(&string, "lru", frames + 1) <= faults_of(&string, "lru", frames));
            CHECK(faults_of(&string, "optimal", frames + 1) <= faults_of(&string, "optimal", frames));
            fifo_anomalies += faults_of(&string, "fifo", frames + 1) > faults_of(&string, "fifo", frames);
            clock_anomalies += faults_of(&string, "clock", frames + 1) > faults_of(&string, "clock", frames);
        }
        free_references(&string);
    }
    CHECK(fifo_anomalies > 0 && clock_anomalies > 0);
}

static void test_extremes(void) {
    uint64_t state = 4;
    for (int round = 0; round < 500; round++) {
        struct reference_string string = random_string(&state);
        int changes = 1;
        for (int i = 1; i < string.count; i++)
            changes += string.pages[i] != string.pages[i - 1];
        for (int i = 0; i < policy_count; i++) {
            CHECK(count_faults(&string, &policies[i], 1, NULL) == changes);
            CHECK(count_faults(&string, &policies[i], string.distinct, NULL) == string.distinct);
            CHECK(count_faults(&string, &policies[i], MAXIMUM_FRAMES, NULL) == string.distinct);
        }
        free_references(&string);
    }
}

static void test_working_set(void) {
    // With a window of 3, page 1 leaves at reference 4 and page 2 at 5, so both fault when they come back.
    // The sizes after each reference are 1, 2, 3, 2, 1, 2 and 3.
    struct reference_string string = parse_valid("1 2 3 3 3 1 2", 0);
    struct working_set set = follow_working_set(&string, 3);
    CHECK(set.faults == 5 && set.largest_size == 3);
    CHECK(set.mean_size > 2 - 1e-9 && set.mean_size < 2 + 1e-9);
    free_references(&string);
    uint64_t state = 1968;
    for (int round = 0; round < 1000; round++) {
        string = random_string(&state);
        int previous = string.count;
        for (int window = 1; window <= string.count + 1; window++) {
            double mean_size;
            set = follow_working_set(&string, window);
            CHECK(set.faults == count_working_set_faults(&string, window, &mean_size));
            CHECK(set.mean_size > mean_size - 1e-9 && set.mean_size < mean_size + 1e-9);
            CHECK(set.faults <= previous && set.largest_size <= window);
            previous = set.faults;
        }
        CHECK(set.faults == string.distinct);
        free_references(&string);
    }
}

// ---------------------------------------------------------------- references

static bool has_pages(const struct reference_string *string, int count, const int *pages, int distinct) {
    if (string->count != count || string->distinct != distinct)
        return false;
    for (int i = 0; i < count; i++)
        if (string->pages[i] != pages[i])
            return false;
    return true;
}

static void expect_errors(int page_size, const char *const *texts, size_t count) {
    for (size_t i = 0; i < count; i++) {
        struct reference_string string;
        char error[256];
        CHECK(!parse(texts[i], page_size, &string, error, sizeof error));
        CHECK(strncmp(error, "test:", 5) == 0 && string.pages == NULL && string.indexes == NULL);
    }
}

static void test_page_reader(void) {
    struct reference_string string = parse_valid("# a comment\n7 0\t7 # another 5\r\n\n999999999#x\n0", 0);
    const int pages[] = {7, 0, 7, 999999999, 0};
    CHECK(has_pages(&string, 5, pages, 3));
    CHECK(string.indexes[0] == 1 && string.indexes[1] == 0 && string.indexes[3] == 2);
    free_references(&string);
    const char *const wrong[] = {"", "# nothing", "1 two 3", "1 -2", "1,2,3", "1 2.5", "9999999999", "0x10"};
    expect_errors(0, wrong, sizeof wrong / sizeof wrong[0]);
}

static void test_trace_reader(void) {
    // With pages of 256 bytes: 0x400 is page 4, 511 is page 1, the four bytes from 0x1fe are in pages 1 and
    // 2, and the last address of 32 bits is in page 0xffffff.
    struct reference_string string =
        parse_valid("# kind address size\nI 0x400 4\nr 511 1\n\nW 0x1FE # both pages\nR 0xffffffff 1\n", 256);
    const int pages[] = {4, 1, 1, 2, 0xffffff};
    CHECK(has_pages(&string, 5, pages, 4));
    free_references(&string);
    const char *const wrong[] = {
        "",         "X 0x10 4",    "R",          "R 0x",      "R 12g",         "R 0x10 zero",
        "R 0x10 0", "R 0x10 4097", "R 0x10 4 4", "READ 0x10", "R 0x100000000", "R -4",
        "5 6 7"};
    expect_errors(256, wrong, sizeof wrong / sizeof wrong[0]);
}

static void test_generator(void) {
    struct locality_model model = {3, 5000, 100, 6, 5000, 0};
    struct reference_string first, second;
    model.stay = MAXIMUM_REFERENCES; // the first locality lasts for the whole string
    generate_references(&model, &first);
    generate_references(&model, &second);
    CHECK(first.count == 5000 && first.distinct == 6);
    CHECK(memcmp(first.pages, second.pages, 5000 * sizeof *first.pages) == 0);
    free_references(&second);
    model.seed = 4;
    generate_references(&model, &second);
    CHECK(memcmp(first.pages, second.pages, 5000 * sizeof *first.pages) != 0);
    free_references(&second);
    free_references(&first);
    // Every reference is a stray, so all the pages appear.
    model.strays = 100;
    generate_references(&model, &first);
    CHECK(first.distinct == 100);
    for (int i = 0; i < first.count; i++)
        CHECK(first.pages[i] >= 0 && first.pages[i] < 100);
    free_references(&first);
}

int main(void) {
    test_cookbook();
    end_group("the cookbook, solved by hand for every policy: each fault and each page that leaves");
    test_belady();
    end_group("Belady's anomaly: with FIFO, four frames fault ten times and three fault nine");
    test_loop();
    end_group("a loop one page longer than the memory always faults, except with the optimal policy");
    test_second_versions();
    end_group(
        "every policy agrees with a version with lists on 2000 random strings, and LRU with the distances");
    test_optimal();
    end_group(
        "optimal never has more faults than the others, nor than any choice of pages on 500 short strings");
    test_more_frames();
    end_group(
        "more frames never mean more faults with LRU and optimal, and sometimes do with FIFO and the clock");
    test_extremes();
    end_group("with one frame, and with one for each page, the policy makes no difference");
    test_working_set();
    end_group("the working set agrees with its definition, and a longer window never faults more");
    test_page_reader();
    end_group("the reader of pages takes comments, tabs and CRLF, and refuses eight wrong files");
    test_trace_reader();
    end_group("the reader of traces divides the addresses into pages, and refuses thirteen wrong files");
    test_generator();
    end_group("the generator repeats itself with the same seed and keeps to the locality");
    printf("%d groups passed, %d failed.\n", groups_passed, groups_failed);
    return groups_failed == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
