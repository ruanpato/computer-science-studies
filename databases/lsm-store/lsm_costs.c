// Measures, in pages, what the store costs, next to what the B+ tree of the DBMS simulator costs with the
// same rows, and then what each setting of the store changes. The numbers are counts and not times, so they
// are the same on every machine.
//
// The numbers of the B+ tree come from a file that the program of the simulator writes, index_costs --csv.
#include "src/output.h"
#include "src/store.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

enum { BATCH = 1000, LOOKUPS = 200, STORY = 70, BAR = 50 }; // the first three are those of index_costs.c

static db_error_t error;
static char folder[512];
static bool markdown;

static void stop(const char *what) {
    fprintf(stderr, "lsm_costs: %s%s%s\n", what, error.text[0] == '\0' ? "" : ": ", error.text);
    exit(1);
}

static void need(bool good) {
    if (!good)
        stop("the store failed");
}

// A whole number with a comma between each three digits. Valid until four calls later.
static const char *thousands(uint64_t number) {
    static char texts[4][32];
    static int last;
    char digits[32], *text = texts[last = (last + 1) % 4], *to = text;
    int length = snprintf(digits, sizeof digits, "%" PRIu64, number);
    for (int i = 0; i < length; i++) {
        if (i > 0 && (length - i) % 3 == 0)
            *to++ = ',';
        *to++ = digits[i];
    }
    *to = '\0';
    return text;
}

// Prints a table as the programs do, or as the README has it.
static void print_table(grid_t *grid) {
    size_t columns = 0;
    while (grid->titles[columns] != NULL)
        columns++;
    if (!markdown) {
        grid_print(grid);
        return;
    }
    for (size_t i = 0; i < columns; i++)
        printf("| %s %s", grid->titles[i], i + 1 == columns ? "|\n" : "");
    for (size_t i = 0; i < columns; i++)
        printf("%s%s", grid->to_the_left >> i & 1 ? "|---" : "|---:", i + 1 == columns ? "|\n" : "");
    for (size_t i = 0; i < grid->count; i++) {
        printf("| %s %s", grid->cells[i], (i + 1) % columns == 0 ? "|\n" : "");
        free(grid->cells[i]);
    }
    free(grid->cells);
    *grid = (grid_t){0};
}

// A store in a new folder

static bool remove_file(const char *name, void *context, db_error_t *no_error) {
    char path[1024];
    (void)no_error;
    snprintf(path, sizeof path, "%s/%s", (const char *)context, name);
    unlink(path);
    return true;
}

static void remove_files(void) {
    disk_t disk = {.folder = folder};
    char lock[1024];
    db_error_t ignored;
    if (access(folder, F_OK) != 0)
        return;
    disk_list(&disk, remove_file, folder, &ignored);
    snprintf(lock, sizeof lock, "%s/lock", folder);
    unlink(lock);
    rmdir(folder);
}

static store_t *new_store(const settings_t *settings) {
    const disk_t without_sync = {.without_sync = true}; // the pages are the same, and there is no crash here
    remove_files();
    store_t *store = store_open(folder, settings, &without_sync, &error);
    need(store != NULL);
    return store;
}

// The key of a row is its id, with the highest byte first so that the order is the one of the numbers. One
// byte more makes a key that comes right after it, and that no row has.
static slice_t key_of(uint64_t id, bool absent, uint8_t *bytes) {
    for (int i = 0; i < 8; i++)
        bytes[i] = (uint8_t)(id >> (56 - 8 * i));
    bytes[8] = 0;
    return (slice_t){bytes, absent ? 9 : 8};
}

static const char story[STORY + 1] = "Somebody forgot this on the bus to Atlantis and says that it is magic.";

// Writes the rows with these ids, all of them in one change.
static void write_rows(store_t *store, const uint64_t *ids, int count) {
    static entry_t changes[BATCH];
    static uint8_t keys[BATCH][9];
    for (int i = 0; i < count; i++)
        changes[i] = (entry_t){key_of(ids[i], false, keys[i]), slice_of(story), false};
    need(store_write(store, changes, (uint32_t)count, &error));
}

// The same rows, in the same order, as the table of index_costs.c.
static void load_rows(store_t *store, uint64_t rows, int batch) {
    uint64_t ids[BATCH];
    for (uint64_t first = 0; first < rows; first += (uint64_t)batch) {
        int count = rows - first < (uint64_t)batch ? (int)(rows - first) : batch;
        for (int i = 0; i < count; i++)
            ids[i] = (first + (uint64_t)i) * 7919 % rows;
        write_rows(store, ids, count);
    }
}

// The pages that a lookup reads.
static uint64_t lookup(store_t *store, uint64_t id, bool absent) {
    static buffer_t buffer;
    uint8_t bytes[9];
    slice_t value;
    bool found;
    uint64_t before = store->costs.lookup_pages;
    need(store_get(store, key_of(id, absent, bytes), &buffer, &value, &found, NULL, NULL, &error));
    if (found == absent || (found && (value.length != STORY || memcmp(value.bytes, story, STORY) != 0)))
        stop("a lookup gave the wrong answer");
    uint64_t pages = store->costs.lookup_pages - before;
    if (pages > store->run_count)
        stop("a lookup read more than one page of each file");
    buffer_free(&buffer);
    return pages;
}

static double lookups(store_t *store, uint64_t rows, bool absent) {
    uint64_t pages = 0;
    for (uint64_t i = 0; i < LOOKUPS; i++)
        pages += lookup(store, i * 104729 % rows, absent); // the rows that index_costs.c asks for
    return (double)pages / LOOKUPS;
}

static bool count_entry(const entry_t *entry, void *context) {
    (void)entry;
    ++*(uint64_t *)context;
    return true;
}

static uint64_t scan(store_t *store, uint64_t first, uint64_t count) {
    uint8_t from[9], to[9];
    uint64_t found = 0, before = store->costs.scan_pages;
    need(store_scan(store, key_of(first, false, from), key_of(first + count, false, to), count_entry, &found,
                    &error));
    if (found != count)
        stop("a scan found another number of rows");
    return store->costs.scan_pages - before;
}

static uint64_t memory_of(const store_t *store) {
    uint64_t memory = 0;
    for (uint32_t i = 0; i < store->run_count; i++)
        memory += run_memory(store->runs[i]);
    return memory;
}

// The store and the B+ tree

static void compare_sizes(FILE *csv) {
    static const char *const read_titles[] = {
        "rows", "files", "index, one row", "store, one row", "store, no row", "store, KiB in memory", NULL};
    static const char *const write_titles[] = {
        "rows",           "index, 1,000 rows", "store, 1,000 rows", "of them, the log",
        "index, one row", "store, one row",    "of them, the log",  NULL};
    grid_t reads = {.titles = read_titles}, writes = {.titles = write_titles};
    char line[256];
    uint64_t rows;
    double with_index, loaded, alone;
    while (fgets(line, sizeof line, csv) != NULL &&
           sscanf(line, "%" SCNu64 ",%*u,%*u,%*d,%*f,%lf,%*f,%lf,%*f,%lf", &rows, &with_index, &loaded,
                  &alone) == 4) {
        store_t *store = new_store(NULL);
        load_rows(store, rows, BATCH);
        store_costs_t many = store->costs;
        grid_add(&reads, "%s", thousands(rows));
        grid_add(&reads, "%" PRIu32, store->run_count);
        grid_add(&reads, "%.2f", with_index);
        grid_add(&reads, "%.2f", lookups(store, rows, false));
        grid_add(&reads, "%.2f", lookups(store, rows, true));
        grid_add(&reads, "%.1f", (double)memory_of(store) / 1024);
        need(store_close(store, &error));
        store = new_store(NULL);
        load_rows(store, rows, 1);
        store_costs_t one = store->costs;
        need(store_close(store, &error));
        grid_add(&writes, "%s", thousands(rows));
        grid_add(&writes, "%.3f", loaded);
        grid_add(&writes, "%.3f", (double)store_pages_written(&many) / (double)rows);
        grid_add(&writes, "%.3f", (double)many.log_pages / (double)rows);
        grid_add(&writes, "%.2f", alone);
        grid_add(&writes, "%.2f", (double)(store_pages_written(&one) + one.pages_merged) / (double)rows);
        grid_add(&writes, "%.2f", (double)one.log_pages / (double)rows);
        if (rows >= 100000 && (double)store_pages_written(&many) / (double)rows > loaded / 2)
            stop("the store did not write less than half of the pages of the index");
    }
    if (reads.count == 0)
        stop("the file does not start as the output of index_costs --csv");
    printf("Pages of 4,096 bytes read to find one row, by the B+ tree index of the simulator and by the "
           "store, and by\nthe store when no row has the key:\n\n");
    print_table(&reads);
    printf("\nPages written for each row, when 1,000 rows come in each change; and pages read and written, "
           "when each\nrow is a change:\n\n");
    print_table(&writes);
}

static void compare_ranges(FILE *csv) {
    static const char *const titles[] = {"rows found",          "full scan", "index, mixed rows",
                                         "index, ordered rows", "store",     NULL};
    grid_t grid = {.titles = titles};
    char line[256];
    uint64_t found, rows, full, mixed, ordered;
    store_t *store = NULL;
    while (fgets(line, sizeof line, csv) != NULL)
        if (sscanf(line, "%" SCNu64 ",%" SCNu64 ",%" SCNu64 ",%" SCNu64 ",%" SCNu64, &found, &rows, &full,
                   &mixed, &ordered) == 5) {
            if (store == NULL) {
                store = new_store(NULL);
                load_rows(store, rows, BATCH);
                printf("\nPages read by a range of ids, among %s rows that came in a mixed order. The last "
                       "column has %" PRIu32 " files to\nread together:\n\n",
                       thousands(rows), store->run_count);
            }
            grid_add(&grid, "%s", thousands(found));
            grid_add(&grid, "%s", thousands(full));
            grid_add(&grid, "%s", thousands(mixed));
            grid_add(&grid, "%s", thousands(ordered));
            grid_add(&grid, "%s", thousands(scan(store, (rows - found) / 2, found)));
        }
    if (store == NULL)
        stop("the file has no ranges");
    print_table(&grid);
    need(store_close(store, &error));
}

// The settings of the store

typedef struct {
    double written, files, present, absent, range, space;
} setting_costs_t;

// xorshift64* of George Marsaglia.
static uint64_t random_below(uint64_t *state, uint64_t limit) {
    *state ^= *state >> 12;
    *state ^= *state << 25;
    *state ^= *state >> 27;
    return (*state * 2685821657736338717u >> 33) % limit;
}

// Writes rows once, and then changes at random times times as many, 100 in each write so that the memtable
// goes to a file close to its limit. What depends on the moment is the mean of what it was after each
// thousand of the last half of the changes.
static setting_costs_t measure_setting(const settings_t *settings, uint64_t rows, int times) {
    setting_costs_t costs = {0};
    uint64_t random = 88172645463325252u, ids[BATCH], samples = 0, live = rows * (ENTRY_HEADER + 8 + STORY);
    store_t *store = new_store(settings);
    load_rows(store, rows, 100);
    store_costs_t before = store->costs;
    uint64_t batches = rows * (uint64_t)times / BATCH;
    for (uint64_t batch = 0; batch < batches; batch++) {
        for (int i = 0; i < BATCH; i++)
            ids[i] = random_below(&random, rows);
        for (int i = 0; i < BATCH; i += 100)
            write_rows(store, ids + i, 100);
        if (batch < batches / 2)
            continue;
        samples++;
        costs.files += store->run_count;
        costs.space += (double)store_bytes(store) / (double)live;
        costs.range += (double)scan(store, random_below(&random, rows - 100), 100);
        for (int i = 0; i < 10; i++) {
            costs.present += (double)lookup(store, random_below(&random, rows), false) / 10;
            costs.absent += (double)lookup(store, random_below(&random, rows - 1), true) / 10;
        }
    }
    uint64_t log_pages = store->costs.log_pages - before.log_pages;
    uint64_t pages = store_pages_written(&store->costs) - store_pages_written(&before) - log_pages;
    uint64_t bytes = pages * settings->page_size + store->costs.log_bytes - before.log_bytes;
    costs.written = (double)bytes / (double)(store->costs.change_bytes - before.change_bytes);
    costs.files /= (double)samples;
    costs.space /= (double)samples;
    costs.range /= (double)samples;
    costs.present /= (double)samples;
    costs.absent /= (double)samples;
    need(store_close(store, &error));
    return costs;
}

static void print_bars(const settings_t *settings, const setting_costs_t *costs, int count) {
    double largest = 0;
    for (int i = 0; i < count; i++)
        if (costs[i].written > largest)
            largest = costs[i].written;
    printf("\nThe write amplification, as bars:\n\n");
    for (int i = 0; i < count; i++) {
        printf("%s %2" PRIu32 " ", policy_name(settings[i].policy), settings[i].fan_out);
        for (int j = 0; j < (int)(costs[i].written / largest * BAR + 0.5); j++)
            putchar(settings[i].policy == POLICY_LEVELING ? '#' : '=');
        printf(" %.2f\n", costs[i].written);
    }
}

static void measure_policies(uint64_t rows, int times) {
    static const uint32_t fan_outs[] = {2, 4, 6, 8, 10};
    static const char *const titles[] = {"policy",  "fan-out", "write amplification", "files",
                                         "one row", "no row",  "100 rows in order",   "space amplification",
                                         NULL};
    grid_t grid = {.titles = titles, .to_the_left = 1};
    settings_t settings[10];
    setting_costs_t costs[10];
    for (int i = 0; i < 10; i++) {
        settings[i] = default_settings;
        settings[i].policy = i < 5 ? POLICY_LEVELING : POLICY_TIERING;
        settings[i].fan_out = fan_outs[i % 5];
        costs[i] = measure_setting(&settings[i], rows, times);
        grid_add(&grid, "%s", policy_name(settings[i].policy));
        grid_add(&grid, "%" PRIu32, settings[i].fan_out);
        grid_add(&grid, "%.2f", costs[i].written);
        grid_add(&grid, "%.1f", costs[i].files);
        grid_add(&grid, "%.2f", costs[i].present);
        grid_add(&grid, "%.2f", costs[i].absent);
        grid_add(&grid, "%.1f", costs[i].range);
        grid_add(&grid, "%.2f", costs[i].space);
        if (i >= 6 && (costs[i].written >= costs[i - 5].written || costs[i].files <= costs[i - 5].files))
            stop("tiering did not write less than leveling, or did not have more files");
    }
    printf(
        "\n%s rows of 84 bytes, and then %s changes of random rows, with a memtable of 64 KiB and 10 bits "
        "for each\nkey. Write amplification: bytes written for each byte of the changes. Files, pages read "
        "by a lookup of a row,\nof a key that no row has and of a range, and space amplification, the "
        "bytes of the files for each byte that\nis alive, are means of the last half of the changes:\n\n",
        thousands(rows), thousands(rows * (uint64_t)times));
    print_table(&grid);
    if (!markdown)
        print_bars(settings, costs, 10);
}

static void measure_filters(uint64_t rows) {
    static const uint32_t bits[] = {0, 2, 4, 6, 8, 10, 12, 16};
    static const char *const titles[] = {"bits for each key",
                                         "hash functions",
                                         "expected mistakes",
                                         "measured mistakes",
                                         "pages read",
                                         "filters, KiB",
                                         NULL};
    grid_t grid = {.titles = titles};
    uint32_t files = 0;
    for (size_t i = 0; i < sizeof bits / sizeof bits[0]; i++) {
        settings_t settings = default_settings;
        double expected = 0, memory = 0;
        settings.policy = POLICY_TIERING;
        settings.bits_per_key = bits[i];
        store_t *store = new_store(&settings);
        load_rows(store, rows, BATCH);
        files = store->run_count;
        for (uint32_t j = 0; j < files; j++) {
            expected += bloom_expected_mistakes(&store->runs[j]->filter, store->runs[j]->entries) / files;
            memory += (double)((store->runs[j]->filter.bits + 7) / 8) / 1024;
        }
        uint64_t pages = 0;
        for (uint64_t id = 0; id < rows - 1; id++)
            pages += lookup(store, id, true);
        const store_costs_t *costs = &store->costs;
        uint64_t asked = costs->filter_no + costs->filter_mistakes;
        double measured = asked == 0 ? 1 : (double)costs->filter_mistakes / (double)asked;
        if (asked > 0 && (measured < expected * 0.8 - 0.0002 || measured > expected * 1.2 + 0.0002))
            stop("the filters are far from the formula");
        grid_add(&grid, "%" PRIu32, bits[i]);
        grid_add(&grid, "%d", store->runs[0]->filter.hashes);
        grid_add(&grid, "%.3f%%", 100 * expected);
        grid_add(&grid, "%.3f%%", 100 * measured);
        grid_add(&grid, "%.3f", (double)pages / (double)(rows - 1));
        grid_add(&grid, "%.1f", memory);
        need(store_close(store, &error));
    }
    printf("\nLookups of %s keys that no row has, in a store of %s rows in %" PRIu32
           " files (tiering, fan-out 4), with Bloom\nfilters of different sizes. A mistake is a filter that "
           "says perhaps:\n\n",
           thousands(rows - 1), thousands(rows), files);
    print_table(&grid);
}

int main(int argc, char **argv) {
    const char *path = NULL;
    bool small = false;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--small") == 0)
            small = true;
        else if (strcmp(argv[i], "--markdown") == 0)
            markdown = true;
        else if (argv[i][0] != '-' && path == NULL)
            path = argv[i];
        else {
            printf("usage: lsm_costs [--small] [--markdown] [file]\n\n"
                   "Counts the pages that the store reads and writes, with each of its settings.\n\n"
                   "  file         the output of build/index_costs --csv, to compare with the B+ tree\n"
                   "  --small      fewer rows\n"
                   "  --markdown   the tables as the README has them\n");
            return strcmp(argv[i], "--help") == 0 ? 0 : 2;
        }
    }
    const char *parent = getenv("TMPDIR");
    snprintf(folder, sizeof folder, "%s/lsm_costs_XXXXXX", parent == NULL ? "/tmp" : parent);
    if (mkdtemp(folder) == NULL) {
        perror(folder);
        return 1;
    }
    atexit(remove_files);
    if (path != NULL) {
        char titles[256];
        FILE *csv = fopen(path, "r");
        if (csv == NULL || fgets(titles, sizeof titles, csv) == NULL) {
            perror(path);
            return 1;
        }
        compare_sizes(csv);
        compare_ranges(csv);
        fclose(csv);
    }
    measure_policies(small ? 5000 : 20000, small ? 4 : 10);
    measure_filters(small ? 5000 : 50000);
    return 0;
}
