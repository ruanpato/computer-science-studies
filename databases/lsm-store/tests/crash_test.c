// Crashes. The store runs once while a watcher writes down every step that it asks the disk to do. Then, for
// each point between two steps, the test builds what a power cut there could leave in the folder, opens it
// with the store, and looks at what is in it: every change that was promised has to be there, and the one
// that was being made is there whole or is not there.
//
// What is left follows the promises of src/disk.h. What was synced is there. What was not may be there, or
// not, or be there in part, or be garbage, and a name may be in the folder or not, in any combination.
#include "folder.h"
#include "model.h"
#include <signal.h>
#include <sys/wait.h>

static db_error_t error;

// The work: some writes, each one with a few changes, and the state after each of them.
enum { WRITES = 70, MOST_CHANGES = 4 };
static entry_t changes[WRITES][MOST_CHANGES];
static uint32_t change_count[WRITES];
static state_t history[WRITES + 1];

static void make_work(uint64_t seed) {
    random_state = seed;
    make_keys(20);
    memset(history, 0, sizeof history);
    for (int i = 0; i < WRITES; i++) {
        change_count[i] = random_below(3) == 0 ? 1 + (uint32_t)random_below(MOST_CHANGES) : 1;
        history[i + 1] = history[i];
        for (uint32_t j = 0; j < change_count[i]; j++)
            changes[i][j] = random_change(&history[i + 1], 200);
    }
}

static void free_work(void) {
    for (int i = 0; i < WRITES; i++)
        for (uint32_t j = 0; j < change_count[i]; j++)
            free((void *)changes[i][j].value.bytes);
}

// The steps

typedef struct {
    step_kind_t kind;
    char name[LONGEST_FILE_NAME + 1], new_name[LONGEST_FILE_NAME + 1];
    uint64_t offset;
    uint8_t *bytes;
    size_t length;
    int promised, asked; // writes that had returned, and that had been called, before this step
} event_t;

typedef struct {
    event_t *events;
    int count, room;
    int promised, asked;
    int fail_from, fail_to; // steps that the disk refuses, or 0 and 0
} trace_t;

static void add_event(trace_t *trace, const step_t *step) {
    if (trace->count == trace->room) {
        trace->room = 2 * trace->room + 64;
        trace->events = realloc(trace->events, (size_t)trace->room * sizeof *trace->events);
    }
    event_t *event = &trace->events[trace->count++];
    *event = (event_t){.kind = step->kind,
                       .offset = step->offset,
                       .length = step->length,
                       .promised = trace->promised,
                       .asked = trace->asked};
    snprintf(event->name, sizeof event->name, "%s", step->kind == STEP_SYNC_FOLDER ? "" : step->name);
    snprintf(event->new_name, sizeof event->new_name, "%s", step->new_name == NULL ? "" : step->new_name);
    if (step->length > 0) {
        event->bytes = malloc(step->length);
        memcpy(event->bytes, step->bytes, step->length);
    }
}

static bool watch(const step_t *step, void *context) {
    trace_t *trace = context;
    add_event(trace, step);
    return trace->count <= trace->fail_from || trace->count > trace->fail_to;
}

static void free_trace(trace_t *trace) {
    for (int i = 0; i < trace->count; i++)
        free(trace->events[i].bytes);
    free(trace->events);
    *trace = (trace_t){0};
}

static store_t *open_watched(const settings_t *settings, trace_t *trace) {
    const disk_t options = {.without_sync = true, .watch = trace == NULL ? NULL : watch, .context = trace};
    return store_open(folder, settings, &options, &error);
}

// Does the work in an empty folder. Returns the number of writes that returned true.
static int do_work(const settings_t *settings, trace_t *trace, store_t **open) {
    empty_folder();
    store_t *store = open_watched(settings, trace);
    for (trace->promised = 0; store != NULL && trace->promised < WRITES; trace->promised++) {
        trace->asked = trace->promised + 1;
        if (!store_write(store, changes[trace->promised], change_count[trace->promised], &error))
            break;
    }
    if (open != NULL)
        *open = store;
    else if (store != NULL)
        store_close(store, &error);
    return trace->promised;
}

// What is left after a crash

typedef enum { LEFT_ALL, LEFT_NOTHING, LEFT_CUT, LEFT_SOMETHING } left_t; // of what was not synced

// The content of the file that a step created, when the first end steps were done.
static uint8_t *content_left(const trace_t *trace, int created, int end, left_t left, size_t cut,
                             size_t *size) {
    char name[LONGEST_FILE_NAME + 1];
    uint8_t *bytes = calloc(1, 1);
    int synced = created, last_append = -1;
    *size = 0;
    strcpy(name, trace->events[created].name);
    for (int pass = 0; pass < 2; pass++) {
        char now[LONGEST_FILE_NAME + 1];
        strcpy(now, name);
        for (int i = created + 1; i < end; i++) {
            const event_t *event = &trace->events[i];
            if (strcmp(event->name, now) != 0)
                continue;
            if (event->kind == STEP_RENAME)
                strcpy(now, event->new_name);
            if (event->kind == STEP_REMOVE || event->kind == STEP_CREATE)
                break; // the file has no name any more, or the name is of another one
            if (pass == 0) {
                if (event->kind == STEP_SYNC)
                    synced = i;
                if (event->kind == STEP_APPEND)
                    last_append = i;
                continue;
            }
            if (event->kind != STEP_APPEND && event->kind != STEP_TRUNCATE)
                continue;
            size_t length = event->length;
            int fate = i < synced || left == LEFT_ALL ? 0 : left == LEFT_NOTHING ? 1 : random_below(5);
            if (left == LEFT_CUT && i >= synced) {
                fate = 0;
                length = i == last_append && i == end - 1 ? cut : length;
            }
            if (fate == 1)
                continue;
            if (event->kind == STEP_TRUNCATE) {
                *size = event->offset < *size ? (size_t)event->offset : *size;
                continue;
            }
            if (fate == 2)
                length = (size_t)random_below((int)length + 1);
            size_t needed = (size_t)event->offset + length;
            if (needed > *size) {
                bytes = realloc(bytes, needed + 1);
                memset(bytes + *size, 0, needed - *size);
                *size = needed;
            }
            memcpy(bytes + event->offset, event->bytes, length);
            for (size_t j = 0; j < length && (fate == 3 || fate == 4); j++)
                if (fate == 3 || j / 16 % 2 == 1) // all of it, or every second piece
                    bytes[event->offset + j] = (uint8_t)random_below(256);
        }
    }
    return bytes;
}

typedef struct {
    char name[LONGEST_FILE_NAME + 1];
    int created; // the step, or -1 for a name that is free
} name_t;

enum { MOST_NAMES = 64 };

static name_t *find_name(name_t *names, const char *name, bool add) {
    name_t *empty = NULL;
    for (int i = 0; i < MOST_NAMES; i++) {
        if (names[i].created >= 0 && strcmp(names[i].name, name) == 0)
            return &names[i];
        if (names[i].created < 0 && empty == NULL)
            empty = &names[i];
    }
    if (!add)
        return NULL;
    if (empty == NULL) {
        printf("FAILED  the test has room for %d names\n", MOST_NAMES);
        exit(1);
    }
    strcpy(empty->name, name);
    empty->created = -1;
    return empty;
}

// Writes to the folder what a crash leaves when the first end steps were done.
static void leave(const trace_t *trace, int end, left_t left, size_t cut) {
    name_t names[MOST_NAMES], now[MOST_NAMES]; // in the folder that survives, and as the program saw them
    int synced = 0;
    for (int i = 0; i < MOST_NAMES; i++)
        names[i].created = now[i].created = -1;
    for (int i = 0; i < end; i++)
        if (trace->events[i].kind == STEP_SYNC_FOLDER)
            synced = i;
    for (int i = 0; i < end; i++) {
        const event_t *event = &trace->events[i];
        bool survives = i < synced || left == LEFT_ALL || left == LEFT_CUT ||
                        (left == LEFT_SOMETHING && random_below(2) == 0);
        if (event->kind == STEP_CREATE) {
            find_name(now, event->name, true)->created = i;
            if (survives)
                find_name(names, event->name, true)->created = i;
        } else if (event->kind == STEP_REMOVE) {
            find_name(now, event->name, false)->created = -1;
            name_t *name = find_name(names, event->name, false);
            if (survives && name != NULL)
                name->created = -1;
        } else if (event->kind == STEP_RENAME) {
            name_t *name = find_name(now, event->name, false);
            int created = name->created;
            name->created = -1;
            find_name(now, event->new_name, true)->created = created;
            name = find_name(names, event->name, false);
            if (survives && name != NULL)
                name->created = -1;
            if (survives)
                find_name(names, event->new_name, true)->created = created;
        }
    }
    empty_folder();
    for (int i = 0; i < MOST_NAMES; i++) {
        char path[1024];
        size_t size;
        if (names[i].created < 0)
            continue;
        uint8_t *bytes = content_left(trace, names[i].created, end, left, cut, &size);
        snprintf(path, sizeof path, "%s/%s", folder, names[i].name);
        FILE *file = fopen(path, "wb");
        if (file == NULL || fwrite(bytes, 1, size, file) != size || fclose(file) != 0) {
            perror(path);
            exit(1);
        }
        free(bytes);
    }
}

// The folder as it is now, as steps that are done and synced.
static bool add_file(const char *name, void *context, db_error_t *no_error) {
    char path[1024];
    static uint8_t bytes[1 << 18];
    (void)no_error;
    snprintf(path, sizeof path, "%s/%s", folder, name);
    FILE *file = fopen(path, "rb");
    size_t size = fread(bytes, 1, sizeof bytes, file);
    fclose(file);
    add_event(context, &(step_t){.kind = STEP_CREATE, .name = name});
    if (size > 0)
        add_event(context, &(step_t){.kind = STEP_APPEND, .name = name, .bytes = bytes, .length = size});
    add_event(context, &(step_t){.kind = STEP_SYNC, .name = name});
    return true;
}

static void photograph(trace_t *trace) {
    disk_t disk = {.folder = folder};
    if (!disk_list(&disk, add_file, trace, &error)) {
        printf("FAILED  %s\n", error.text);
        exit(1);
    }
    add_event(trace, &(step_t){.kind = STEP_SYNC_FOLDER});
}

// Opens what is left, and says whether it is the state after the promised writes, or after the one that was
// being made too. Then makes one change more, and opens it again.
static bool opens_right(const settings_t *settings, int promised, int asked, trace_t *trace) {
    store_t *store = open_watched(settings, trace);
    if (store == NULL)
        return false;
    const state_t *state = same_state(store, &history[asked], &error)      ? &history[asked]
                           : same_state(store, &history[promised], &error) ? &history[promised]
                                                                           : NULL;
    bool good = state != NULL && store_check(store, &error);
    if (trace != NULL || !good) {
        store->disk.watch = NULL;
        store_close(store, &error);
        return good;
    }
    state_t after = *state;
    cell_t cell = {12345, 30};
    uint8_t *bytes = value_bytes(cell);
    good = store_put(store, keys[7], (slice_t){bytes, cell.length}, &error) && store_close(store, &error);
    free(bytes);
    after.cells[7] = cell;
    store = good ? open_watched(settings, NULL) : NULL;
    good = store != NULL && same_state(store, &after, &error) && store_close(store, &error);
    return good;
}

typedef struct {
    int points, crashes, wrong;
} result_t;

static void judge(result_t *result, const settings_t *settings, const trace_t *trace, int end, bool verbose) {
    int last = end < trace->count ? end : trace->count - 1;
    int promised = end < trace->count ? trace->events[last].promised : trace->promised;
    int asked = end < trace->count ? trace->events[last].asked : trace->promised;
    result->crashes++;
    if (opens_right(settings, promised, asked, NULL))
        return;
    if (verbose && result->wrong++ < 5)
        printf("FAILED  a crash after step %d of %d: %s\n", end, trace->count,
               error.text[0] == '\0' ? "another state" : error.text);
    else if (!verbose)
        result->wrong++;
}

// A crash at each step of opening what another crash left.
static void crash_again(result_t *result, const settings_t *settings, int promised, int asked) {
    trace_t trace = {.promised = promised, .asked = asked};
    photograph(&trace);
    int start = trace.count;
    if (!opens_right(settings, promised, asked, &trace))
        result->wrong++;
    for (int end = start; end <= trace.count && trace.count > start; end++)
        for (int left = LEFT_ALL; left <= LEFT_SOMETHING; left++)
            if (left != LEFT_CUT) {
                leave(&trace, end, (left_t)left, 0);
                result->crashes++;
                if (!opens_right(settings, promised, asked, NULL) && result->wrong++ < 5)
                    printf("FAILED  a second crash, at step %d of the opening: %s\n", end - start,
                           error.text);
            }
    free_trace(&trace);
}

static result_t crash_everywhere(const settings_t *settings, const trace_t *trace, int tries, bool verbose) {
    result_t result = {0};
    for (int end = 0; end <= trace->count; end++) {
        result.points++;
        for (int i = 0; i < 2 + tries; i++) {
            error.text[0] = '\0';
            left_t left = i == 0 ? LEFT_ALL : i == 1 ? LEFT_NOTHING : LEFT_SOMETHING;
            uint64_t before = random_state;
            leave(trace, end, left, 0);
            judge(&result, settings, trace, end, verbose);
            if (!verbose || i != 2)
                continue;
            // The same folder again, to stop in the middle of opening it.
            random_state = before;
            leave(trace, end, left, 0);
            crash_again(&result, settings, end < trace->count ? trace->events[end].promised : trace->promised,
                        end < trace->count ? trace->events[end].asked : trace->promised);
        }
    }
    return result;
}

static const settings_t leveling = {128, 400, POLICY_LEVELING, 2, 10};
static const settings_t tiering = {128, 400, POLICY_TIERING, 2, 10};

static void test_crashes(const settings_t *settings) {
    trace_t trace = {0};
    char sentence[300];
    make_work(settings->policy == POLICY_LEVELING ? 11 : 12);
    CHECK(do_work(settings, &trace, NULL) == WRITES);
    result_t result = crash_everywhere(settings, &trace, 4, true);
    CHECK(result.wrong == 0 && result.points > 400);
    snprintf(sentence, sizeof sentence,
             "%s: %d writes, %d points to stop at, %d crashes, also while opening again, and no promised "
             "change is lost",
             policy_name(settings->policy), WRITES, result.points, result.crashes);
    pass(sentence);
    free_trace(&trace);
    free_work();
}

// Every write to a log, cut at each of its bytes.
static void test_cut_writes(void) {
    trace_t trace = {0};
    result_t result = {0};
    char sentence[200];
    make_work(13);
    CHECK(do_work(&leveling, &trace, NULL) == WRITES);
    for (int i = 0; i < trace.count; i++) {
        const event_t *event = &trace.events[i];
        if (event->kind != STEP_APPEND || strstr(event->name, ".log") == NULL)
            continue;
        for (size_t cut = 0; cut <= event->length; cut++) {
            leave(&trace, i + 1, LEFT_CUT, cut);
            judge(&result, &leveling, &trace, i + 1, true);
        }
    }
    CHECK(result.wrong == 0 && result.crashes > WRITES * 20);
    snprintf(sentence, sizeof sentence,
             "each write to a log cut at each of its bytes, %d cuts, loses that write alone", result.crashes);
    pass(sentence);
    free_trace(&trace);
    free_work();
}

// The rules, each one broken on purpose by changing the list of steps: the crashes have to notice.

static bool ends_with(const char *name, const char *end) {
    size_t length = strlen(name), end_length = strlen(end);
    return length >= end_length && strcmp(name + length - end_length, end) == 0;
}

// Takes out the syncs of the files whose name ends like this.
static void forget_syncs(trace_t *trace, const char *end) {
    for (int i = 0; i < trace->count; i++)
        if (trace->events[i].kind == STEP_SYNC && ends_with(trace->events[i].name, end))
            trace->events[i] = (event_t){.kind = STEP_TRUNCATE,
                                         .name = "nothing",
                                         .promised = trace->events[i].promised,
                                         .asked = trace->events[i].asked};
}

// Takes out the syncs of the folder that come right after a rename, or the other ones.
static void forget_folder_syncs(trace_t *trace, bool after_rename) {
    for (int i = 1; i < trace->count; i++)
        if (trace->events[i].kind == STEP_SYNC_FOLDER &&
            (trace->events[i - 1].kind == STEP_RENAME) == after_rename) {
            trace->events[i].kind = STEP_TRUNCATE;
            strcpy(trace->events[i].name, "nothing");
        }
}

// Does each removal of these files before the manifest that does not have them.
static void remove_too_soon(trace_t *trace, const char *end) {
    for (int i = 0; i < trace->count; i++) {
        if (trace->events[i].kind != STEP_REMOVE || !ends_with(trace->events[i].name, end))
            continue;
        event_t moved = trace->events[i];
        int to = i;
        for (; to > 0 && !(trace->events[to].kind == STEP_CREATE &&
                           strcmp(trace->events[to].name, "manifest.new") == 0);
             to--)
            trace->events[to] = trace->events[to - 1];
        moved.promised = trace->events[to].promised;
        moved.asked = trace->events[to].asked;
        trace->events[to] = moved;
    }
}

static void test_broken_rules(void) {
    static const char *const names[] = {"the sync of the log",
                                        "the sync of the sorted files",
                                        "the sync of the new manifest",
                                        "the sync of the folder before the manifest",
                                        "the sync of the folder after the manifest",
                                        "the old log after the manifest",
                                        "the merged files after the manifest"};
    for (int rule = 0; rule < 7; rule++) {
        trace_t trace = {0};
        char sentence[200];
        make_work(14);
        CHECK(do_work(&leveling, &trace, NULL) == WRITES);
        if (rule == 3 || rule == 4)
            forget_folder_syncs(&trace, rule == 4);
        else if (rule < 3)
            forget_syncs(&trace, rule == 0 ? ".log" : rule == 1 ? ".run" : "manifest.new");
        else
            remove_too_soon(&trace, rule == 5 ? ".log" : ".run");
        result_t result = crash_everywhere(&leveling, &trace, 2, false);
        CHECK(result.wrong > 0);
        snprintf(sentence, sizeof sentence, "without %s, %d of %d crashes lose something", names[rule],
                 result.wrong, result.crashes);
        pass(sentence);
        free_trace(&trace);
        free_work();
    }
}

// A disk that refuses a step, once or from there on.
static void test_failing_disk(void) {
    trace_t trace = {0};
    char sentence[200];
    make_work(15);
    CHECK(do_work(&tiering, &trace, NULL) == WRITES);
    int steps = trace.count, wrong = 0;
    free_trace(&trace);
    for (int step = 0; step < steps; step++)
        for (int forever = 0; forever < 2; forever++) {
            store_t *store;
            error.text[0] = '\0';
            trace = (trace_t){.fail_from = step, .fail_to = forever ? INT32_MAX : step + 1};
            int promised = do_work(&tiering, &trace, &store),
                asked = promised < WRITES ? promised + 1 : WRITES;
            bool good = promised == WRITES || strstr(error.text, "Input/output error") != NULL;
            if (store != NULL) {
                trace.fail_to = 0;
                db_error_t refusal;
                // What is in memory still answers, and the store takes no more changes.
                good = good && (same_state(store, &history[asked], &error) ||
                                same_state(store, &history[promised], &error));
                good = good && (promised == WRITES || !store_write(store, changes[0], 1, &refusal));
                good = store_close(store, &error) && good;
            }
            if (!good || !opens_right(&tiering, promised, asked, NULL))
                wrong++;
            free_trace(&trace);
        }
    CHECK(wrong == 0);
    snprintf(
        sentence, sizeof sentence,
        "a disk that fails at any of %d steps, once or for good, gives an error and loses no promised change",
        steps);
    pass(sentence);
    free_work();
}

// A process that is killed, with no model of a disk in between.
static void test_killed(void) {
    make_work(16);
    for (int round = 0; round < 40; round++) {
        int answers[2], wanted = random_below(WRITES), promised = 0, status;
        char byte;
        empty_folder();
        fflush(stdout);
        if (pipe(answers) != 0)
            exit(1);
        pid_t child = fork();
        if (child == 0) {
            store_t *store = store_open(folder, &tiering, NULL, &error);
            for (int i = 0; store != NULL && i < WRITES; i++)
                if (!store_write(store, changes[i], change_count[i], &error) ||
                    write(answers[1], "+", 1) != 1)
                    _exit(1);
            while (store != NULL)
                pause();
            _exit(1);
        }
        close(answers[1]);
        while (promised < wanted && read(answers[0], &byte, 1) == 1)
            promised++;
        CHECK(promised == wanted && kill(child, SIGKILL) == 0);
        CHECK(waitpid(child, &status, 0) == child && WIFSIGNALED(status));
        while (read(answers[0], &byte, 1) == 1) // what it wrote before it died
            promised++;
        close(answers[0]);
        CHECK(opens_right(&tiering, promised, promised < WRITES ? promised + 1 : promised, NULL));
    }
    free_work();
    pass("a program killed in the middle of its work, 40 times, finds every change that it was told about");
}

int main(void) {
    make_folder();
    test_crashes(&leveling);
    test_crashes(&tiering);
    test_cut_writes();
    test_broken_rules();
    test_failing_disk();
    test_killed();
    remove_folder();
    return failures == 0 ? 0 : 1;
}
