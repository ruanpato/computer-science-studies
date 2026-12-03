// A terminal for the store: put, get, delete and scan keys, and look at what is in the memory and on the
// disk.
#include "src/output.h"
#include "src/store.h"
#include <ctype.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

enum { TOGETHER = 100 }; // the sightings of .fill in one write

#define DEFAULT_FOLDER "build/store"

typedef struct {
    store_t *store;
    bool quit;
} shell_t;

static void print_usage(FILE *file) {
    fprintf(
        file,
        "usage: lsm [options] [folder]\n\n"
        "Opens the key-value store of a folder, " DEFAULT_FOLDER " when none is given, and takes commands.\n"
        "A folder that does not exist gets a new store, with these settings:\n\n"
        "  --page-size BYTES      size of a page, a power of two from 128 to 32768 (4096)\n"
        "  --memtable BYTES       size that sends the memtable to a file (65536)\n"
        "  --policy NAME          when to merge files: leveling or tiering (leveling)\n"
        "  --fan-out NUMBER       how many times larger each level is (4)\n"
        "  --bits-per-key NUMBER  bits of the Bloom filters, 0 for none (10)\n\n"
        "  --no-sync              does not wait for the disk after each change: faster, and a power cut may\n"
        "                         damage the store. The end of the program alone does not\n"
        "  --no-color             no colours, as with the variable NO_COLOR\n"
        "  --help                 this text\n");
}

static void print_help(void) {
    printf("  put KEY VALUE       gives a value to a key. The value goes to the end of the line\n"
           "  get KEY             shows the value of a key\n"
           "  delete KEY          removes a key\n"
           "  scan [FROM [TO]]    shows the keys in order, from FROM to the one before TO\n"
           "  count [FROM [TO]]   counts them\n\n"
           "  .trace KEY          says where a lookup looks, and what each place answers\n"
           "  .files              shows the memtable, the log and the sorted files of each level\n"
           "  .run FILE [PAGE]    shows the pages of a sorted file, or the entries of one of them\n"
           "  .costs              counts what was read and written since the store was opened\n"
           "  .flush              sends the memtable to a file now\n"
           "  .compact            merges everything into one file\n"
           "  .check              reads every file and checks it\n"
           "  .fill COUNT         adds that many sightings of animals that nobody saw\n"
           "  .crash              stops the program at once, without closing the store\n"
           "  .quit               closes the store and leaves\n\n"
           "A key with spaces goes between single quotes, and a quote inside of them is written twice: "
           "'boto''s hat'.\n");
}

// Words

// Takes the next word of a line, or what is between quotes. Returns false when a quote does not end.
static bool next_word(char **text, slice_t *word) {
    char *from = *text + strspn(*text, " \t"), *to = from, *start = from;
    if (*from != '\'') {
        from += strcspn(from, " \t");
        *word = (slice_t){(uint8_t *)start, (uint32_t)(from - start)};
        *text = from;
        return true;
    }
    for (from++; *from != '\0'; from++) {
        if (*from == '\'' && *++from != '\'') {
            *word = (slice_t){(uint8_t *)start, (uint32_t)(to - start)};
            *text = from;
            return *from == '\0' || *from == ' ' || *from == '\t';
        }
        *to++ = *from;
    }
    return false;
}

static bool is_empty(const char *text) {
    return text[strspn(text, " \t")] == '\0';
}

static bool parse_number(slice_t word, uint32_t *number) {
    uint64_t value = 0;
    for (uint32_t i = 0; i < word.length; i++) {
        if (!isdigit(word.bytes[i]) || value > 1u << 30)
            return false;
        value = 10 * value + (uint64_t)(word.bytes[i] - '0');
    }
    *number = (uint32_t)value;
    return word.length > 0 && value <= 1u << 30;
}

// Changes

static const char *plural(uint64_t count, const char *one, const char *many) {
    return count == 1 ? one : many;
}

// Says what a command wrote, from the counts before it.
static void print_written(const store_t *store, const store_costs_t *before) {
    const store_costs_t *now = &store->costs;
    uint64_t files = now->flush_pages - before->flush_pages;
    uint64_t merges = now->compactions - before->compactions, moves = now->moves - before->moves;
    uint64_t tombstones = now->tombstones_dropped - before->tombstones_dropped;
    uint64_t values = now->entries_dropped - before->entries_dropped - tombstones;
    printf("%spages written: %" PRIu64 " (%" PRIu64 " log, %" PRIu64 " flush, %" PRIu64 " merges, %" PRIu64
           " manifest)%s\n",
           color_on(GREY), store_pages_written(now) - store_pages_written(before),
           now->log_pages - before->log_pages, files, now->compaction_pages - before->compaction_pages,
           now->manifest_pages - before->manifest_pages, color_off());
    if (now->flushes > before->flushes + 1)
        printf("The memtable went to a sorted file %" PRIu64 " times.\n", now->flushes - before->flushes);
    else if (now->flushes > before->flushes)
        printf("The memtable went to a sorted file%s.\n",
               files == 0 ? ", which would be empty and was not made" : "");
    if (merges > 0)
        printf("%" PRIu64 " %s read %" PRIu64 " pages.\n", merges, plural(merges, "merge", "merges"),
               now->pages_merged - before->pages_merged);
    if (values + tombstones > 0)
        printf("Dropped on the way: %" PRIu64 " old %s and %" PRIu64 " %s.\n", values,
               plural(values, "value", "values"), tombstones, plural(tombstones, "tombstone", "tombstones"));
    if (moves > 0)
        printf("%" PRIu64 " %s went down a level without being written again.\n", moves,
               plural(moves, "file", "files"));
}

static bool command_put(shell_t *shell, char *line, db_error_t *error) {
    slice_t key, value;
    store_costs_t before = shell->store->costs;
    if (!next_word(&line, &key) || key.length == 0 || is_empty(line))
        return fail(error, "use put KEY VALUE, as in: put boto pink");
    line += strspn(line, " \t");
    if (*line != '\'')
        value = slice_of(line);
    else if (!next_word(&line, &value) || !is_empty(line))
        return fail(error, "the quotes of the value do not match");
    if (!store_put(shell->store, key, value, error))
        return false;
    print_written(shell->store, &before);
    return true;
}

static bool command_delete(shell_t *shell, slice_t key, db_error_t *error) {
    store_costs_t before = shell->store->costs;
    if (!store_delete(shell->store, key, error))
        return false;
    print_written(shell->store, &before);
    return true;
}

// Sightings of animals, with the same names in the same order each time, up to 100 in each write.
static bool command_fill(shell_t *shell, slice_t word, db_error_t *error) {
    static const char *const animals[] = {"anteater",   "boto",   "caiman", "capybara", "jacana",
                                          "maned-wolf", "ocelot", "sloth",  "tapir",    "toucan"};
    static const char *const doings[] = {"asleep",
                                         "eating the sign",
                                         "queueing for coffee",
                                         "wearing a hat",
                                         "reading the map upside down",
                                         "in the car park",
                                         "late"};
    store_costs_t before = shell->store->costs;
    uint32_t count;
    if (!parse_number(word, &count) || count == 0 || count > 1000000)
        return fail(error, "use .fill COUNT, with a number from 1 to 1000000");
    for (uint32_t first = 0; first < count; first += TOGETHER) {
        char keys[TOGETHER][32];
        entry_t changes[TOGETHER];
        uint32_t i = 0;
        for (; i < TOGETHER && first + i < count; i++) {
            uint32_t mixed = (first + i) * 2654435761u;
            snprintf(keys[i], sizeof keys[i], "%s-%04" PRIu32, animals[(mixed >> 20) % 10],
                     (mixed >> 4) % 10000);
            changes[i] = (entry_t){slice_of(keys[i]), slice_of(doings[(mixed >> 12) % 7]), false};
        }
        if (!store_write(shell->store, changes, i, error))
            return false;
    }
    printf("%" PRIu32 " %s.\n", count, plural(count, "sighting was written", "sightings were written"));
    print_written(shell->store, &before);
    return true;
}

// Questions

static void print_look(const look_t *look, void *context) {
    static const char *const answers[] = {"the key is outside of its first and last keys",
                                          "the filter says no", "it is not there",
                                          "a tombstone: it was deleted", "found"};
    grid_t *grid = context;
    bool mistake = look->run != NULL && look->run->filter.bits > 0 && look->result == LOOK_NOT_THERE;
    grid_add(grid, "%s", look->run == NULL ? "memtable" : look->run->file.name);
    if (look->run == NULL)
        grid_add(grid, "-");
    else
        grid_add(grid, "%" PRIu32, look->run->level);
    grid_add(grid, "%" PRIu64, look->pages);
    grid_add(grid, "%s", mistake ? "the filter says perhaps, and it is not there" : answers[look->result]);
}

static bool command_get(shell_t *shell, slice_t key, bool trace, db_error_t *error) {
    static const char *const titles[] = {"place", "level", "pages read", "answer", NULL};
    grid_t grid = {.titles = titles, .to_the_left = 1 | 8};
    buffer_t buffer = {0};
    slice_t value;
    bool found;
    store_costs_t before = shell->store->costs;
    const store_costs_t *now = &shell->store->costs;
    bool good =
        store_get(shell->store, key, &buffer, &value, &found, trace ? print_look : NULL, &grid, error);
    if (grid.count > 0)
        grid_print(&grid);
    if (good) {
        printf("%s%s%s\n", color_on(found ? GREEN : YELLOW),
               found ? show_bytes(value, 90) : "There is no such key.", color_off());
        printf("%spages read: %" PRIu64 ", files that a filter refused: %" PRIu64 "%s\n", color_on(GREY),
               now->lookup_pages - before.lookup_pages, now->filter_no - before.filter_no, color_off());
    }
    buffer_free(&buffer);
    return good;
}

typedef struct {
    grid_t grid;
    uint64_t count;
    bool only_count;
} scan_t;

static bool take_entry(const entry_t *entry, void *context) {
    scan_t *scan = context;
    scan->count++;
    if (!scan->only_count) {
        grid_add(&scan->grid, "%s", show_bytes(entry->key, 30));
        grid_add(&scan->grid, "%s", show_bytes(entry->value, 60));
    }
    return true;
}

static bool command_scan(shell_t *shell, slice_t from, slice_t to, bool only_count, db_error_t *error) {
    static const char *const titles[] = {"key", "value", NULL};
    scan_t scan = {{.titles = titles, .to_the_left = 3}, 0, only_count};
    uint64_t before = shell->store->costs.scan_pages;
    bool good = store_scan(shell->store, from, to, take_entry, &scan, error);
    if (scan.grid.count > 0)
        grid_print(&scan.grid);
    if (good)
        printf("%" PRIu64 " %s.\n%spages read: %" PRIu64 "%s\n", scan.count,
               plural(scan.count, "key", "keys"), color_on(GREY), shell->store->costs.scan_pages - before,
               color_off());
    return good;
}

// Looking inside

static void command_files(const shell_t *shell) {
    static const char *const titles[] = {"level",       "file",      "entries",  "tombstones", "pages",
                                         "other pages", "first key", "last key", NULL};
    const store_t *store = shell->store;
    const settings_t *settings = &store->settings;
    grid_t grid = {.titles = titles, .to_the_left = 2 | 64 | 128};
    printf("%s, fan-out %" PRIu32 ", pages of %" PRIu32 " bytes, %" PRIu32
           " bits for each key in the filters\n",
           policy_name(settings->policy), settings->fan_out, settings->page_size, settings->bits_per_key);
    printf("memtable: %" PRIu64 " %s, %" PRIu64 " of %" PRIu32 " bytes; %s: %" PRIu64 " bytes\n",
           memtable_count(store->memtable), plural(memtable_count(store->memtable), "key", "keys"),
           memtable_bytes(store->memtable), settings->memtable_bytes, store->log.file.name,
           store->log.file.size);
    for (uint32_t i = 0; i < store->run_count; i++) {
        const run_t *run = store->runs[i];
        grid_add(&grid, "%" PRIu32, run->level);
        grid_add(&grid, "%s", run->file.name);
        grid_add(&grid, "%" PRIu64, run->entries);
        grid_add(&grid, "%" PRIu64, run->tombstones);
        grid_add(&grid, "%" PRIu32, run->entry_pages);
        grid_add(&grid, "%" PRIu32, run_pages(run) - run->entry_pages);
        grid_add(&grid, "%s", show_bytes(run->index[0].key, 24));
        grid_add(&grid, "%s", show_bytes(run->last_key, 24));
    }
    if (store->run_count > 0)
        grid_print(&grid);
    else
        printf("There are no sorted files yet.\n");
}

static bool show_page(const run_t *run, uint32_t position, db_error_t *error) {
    static const char *const titles[] = {"key", "value", NULL};
    grid_t grid = {.titles = titles, .to_the_left = 3};
    run_cursor_t cursor;
    uint64_t pages = 0;
    bool good = cursor_start(&cursor, run, run->index[position].key, &pages, error);
    while (good && !cursor.at_end && cursor.position == position) {
        grid_add(&grid, "%s", show_bytes(cursor.entry.key, 30));
        grid_add(&grid, "%s", cursor.entry.deleted ? "(tombstone)" : show_bytes(cursor.entry.value, 60));
        good = cursor_next(&cursor, error);
    }
    cursor_close(&cursor);
    if (grid.count > 0)
        grid_print(&grid);
    return good;
}

static void show_run(const run_t *run) {
    static const char *const titles[] = {"page", "starts with", NULL};
    grid_t grid = {.titles = titles, .to_the_left = 2};
    for (uint32_t i = 0; i < run->index_count; i++) {
        uint32_t next = i + 1 < run->index_count ? run->index[i + 1].page : run->entry_pages;
        grid_add(&grid, "%" PRIu32, run->index[i].page);
        grid_add(&grid, "%s%s", show_bytes(run->index[i].key, 40),
                 next > run->index[i].page + 1 ? ", and continues in the next pages" : "");
    }
    printf("The sparse index, which is in memory, has %" PRIu32 " of the %" PRIu64 " keys:\n",
           run->index_count, run->entries);
    grid_print(&grid);
    printf("After them, the index takes %" PRIu32 " %s, the filter %" PRIu32 ", and the footer 1.\n",
           run->index_pages, plural(run->index_pages, "page", "pages"), run->filter_pages);
    if (run->filter.bits > 0)
        printf(
            "The filter has %" PRIu64 " bits and %d hash functions, and should take %.2f%% of the other keys "
            "for its own.\n",
            run->filter.bits, run->filter.hashes, 100 * bloom_expected_mistakes(&run->filter, run->entries));
}

static bool command_run(const shell_t *shell, slice_t number_word, slice_t page_word, db_error_t *error) {
    const run_t *run = NULL;
    uint32_t number, page = 0;
    if (!parse_number(number_word, &number) || (page_word.length > 0 && !parse_number(page_word, &page)))
        return fail(error, "use .run FILE or .run FILE PAGE, with their numbers, as in: .run 4 0");
    for (uint32_t i = 0; i < shell->store->run_count; i++)
        if (shell->store->runs[i]->number == number)
            run = shell->store->runs[i];
    if (run == NULL)
        return fail(error, "there is no sorted file with the number %" PRIu32 ". .files lists them", number);
    if (page_word.length == 0) {
        show_run(run);
        return true;
    }
    for (uint32_t i = 0; i < run->index_count; i++)
        if (run->index[i].page == page)
            return show_page(run, i, error);
    return fail(error, "no entry starts in page %" PRIu32 " of %s. .run %" PRIu32 " lists its pages", page,
                run->file.name, number);
}

static bool add_size(const entry_t *entry, void *context) {
    *(uint64_t *)context += entry_size(entry);
    return true;
}

static void add_cost(grid_t *grid, const char *what, uint64_t times, uint64_t pages) {
    grid_add(grid, "%s", what);
    grid_add(grid, "%" PRIu64, times);
    grid_add(grid, "%" PRIu64, pages);
}

static bool command_costs(shell_t *shell, db_error_t *error) {
    static const char *const titles[] = {"written by", "times", "pages", NULL};
    store_t *store = shell->store;
    store_costs_t costs = store->costs;
    grid_t grid = {.titles = titles, .to_the_left = 1};
    uint64_t live = 0, bytes = store_pages_written(&costs) * store->settings.page_size;
    bool good = store_scan(store, (slice_t){0}, (slice_t){0}, add_size, &live, error);
    store->costs = costs; // that scan was only to know what is alive
    if (!good)
        return false;
    add_cost(&grid, "the log", costs.changes, costs.log_pages);
    add_cost(&grid, "flushes", costs.flushes, costs.flush_pages);
    add_cost(&grid, "merges", costs.compactions, costs.compaction_pages);
    add_cost(&grid, "the manifest", costs.manifest_pages, costs.manifest_pages);
    grid_print(&grid);
    printf("Merges read %" PRIu64 " pages. Lookups: %" PRIu64 ", which read %" PRIu64 ". Scans: %" PRIu64
           ", which read %" PRIu64 ".\n",
           costs.pages_merged, costs.lookups, costs.lookup_pages, costs.scans, costs.scan_pages);
    if (costs.filter_yes + costs.filter_no > 0)
        printf("The filters said no %" PRIu64 " times and perhaps %" PRIu64 " times, %" PRIu64
               " of them by mistake.\n",
               costs.filter_no, costs.filter_yes, costs.filter_mistakes);
    if (costs.change_bytes > 0)
        printf("Write amplification: %.2f, for %" PRIu64 " bytes of changes.\n",
               (double)bytes / (double)costs.change_bytes, costs.change_bytes);
    if (live > 0)
        printf("Space amplification: %.2f, for %" PRIu64 " bytes that are alive.\n",
               (double)store_bytes(store) / (double)live, live);
    return true;
}

// The commands

static bool run_plain(shell_t *shell, const char *name, db_error_t *error) {
    store_costs_t before = shell->store->costs;
    if (strcmp(name, ".costs") == 0)
        return command_costs(shell, error);
    if (strcmp(name, ".flush") == 0 || strcmp(name, ".compact") == 0) {
        if (!(name[1] == 'f' ? store_flush : store_compact)(shell->store, error))
            return false;
        print_written(shell->store, &before);
    } else if (strcmp(name, ".check") == 0) {
        if (!store_check(shell->store, error))
            return false;
        printf("%sEvery sorted file is right.%s\n", color_on(GREEN), color_off());
    } else if (strcmp(name, ".crash") == 0) {
        fflush(stdout);
        _exit(3);
    } else if (strcmp(name, ".files") == 0)
        command_files(shell);
    else if (strcmp(name, ".quit") == 0 || strcmp(name, ".exit") == 0)
        shell->quit = true;
    else if (strcmp(name, ".help") == 0)
        print_help();
    else
        return fail(error, "there is no such command. Try .help");
    return true;
}

static bool run_line(shell_t *shell, char *line, db_error_t *error) {
    slice_t command, first, second;
    char name[16] = "";
    if (!next_word(&line, &command))
        return fail(error, "a quote does not end");
    if (command.length < sizeof name)
        memcpy(name, command.bytes, command.length);
    if (strcmp(name, "put") == 0)
        return command_put(shell, line, error);
    if (!next_word(&line, &first) || !next_word(&line, &second) || !is_empty(line))
        return fail(error, "there are too many words, or a quote that does not end. A key with spaces goes "
                           "between single quotes");
    if (strcmp(name, "scan") == 0 || strcmp(name, "count") == 0)
        return command_scan(shell, first, second, *name == 'c', error);
    if (strcmp(name, ".run") == 0)
        return command_run(shell, first, second, error);
    bool is_delete = strcmp(name, "delete") == 0, is_trace = strcmp(name, ".trace") == 0;
    if (is_delete || is_trace || strcmp(name, "get") == 0) {
        if (first.length == 0 || second.length > 0)
            return fail(error, "use %s KEY. A key with spaces goes between single quotes", name);
        return is_delete ? command_delete(shell, first, error) : command_get(shell, first, is_trace, error);
    }
    if (strcmp(name, ".fill") == 0 && second.length == 0)
        return command_fill(shell, first, error);
    if (first.length > 0)
        return fail(error, "there is no such command, or it takes no more words. Try .help");
    return run_plain(shell, name, error);
}

// Takes commands until the end of the input. Returns false when one of them failed.
static bool run_shell(shell_t *shell) {
    bool interactive = isatty(STDIN_FILENO), good = true;
    char *line = NULL;
    size_t room = 0;
    while (!shell->quit) {
        db_error_t error = {""};
        if (interactive)
            printf("lsm> ");
        fflush(stdout);
        ssize_t length = getline(&line, &room, stdin);
        if (length < 0) {
            if (interactive)
                printf("\n");
            break;
        }
        while (length > 0 && (line[length - 1] == '\n' || line[length - 1] == '\r'))
            line[--length] = '\0';
        if (is_empty(line) || line[strspn(line, " \t")] == '#')
            continue;
        if (!interactive)
            printf("lsm> %s\n", line);
        if (!run_line(shell, line, &error)) {
            printf("%serror:%s %s\n", color_on(RED), color_off(), error.text);
            good = false;
        }
    }
    free(line);
    return good || interactive;
}

static bool take_options(int argc, char **argv, settings_t *settings, const char **folder, bool *colors,
                         bool *without_sync) {
    const struct {
        const char *name;
        uint32_t *number;
    } numbers[] = {{"--page-size", &settings->page_size},
                   {"--memtable", &settings->memtable_bytes},
                   {"--fan-out", &settings->fan_out},
                   {"--bits-per-key", &settings->bits_per_key}};
    for (int i = 1; i < argc; i++) {
        uint32_t *number = NULL;
        for (size_t j = 0; j < sizeof numbers / sizeof numbers[0]; j++)
            if (strcmp(argv[i], numbers[j].name) == 0)
                number = numbers[j].number;
        if (number != NULL) {
            if (++i == argc || !parse_number(slice_of(argv[i]), number)) {
                fprintf(stderr, "error: %s needs a whole number\n", argv[i - 1]);
                return false;
            }
        } else if (strcmp(argv[i], "--policy") == 0) {
            if (++i == argc || !policy_from_name(argv[i], &settings->policy)) {
                fprintf(stderr, "error: --policy is leveling or tiering\n");
                return false;
            }
        } else if (strcmp(argv[i], "--no-color") == 0)
            *colors = false;
        else if (strcmp(argv[i], "--no-sync") == 0)
            *without_sync = true;
        else if (argv[i][0] == '-' || *folder != NULL) {
            fprintf(stderr, "error: %s was not expected\n\n", argv[i]);
            print_usage(stderr);
            return false;
        } else
            *folder = argv[i];
    }
    return true;
}

static void greet(const store_t *store) {
    if (store->created)
        printf("A new store in %s.", store->disk.folder);
    else
        printf("The store of %s: %" PRIu32 " sorted %s, and %" PRIu64 " %s from the log.", store->disk.folder,
               store->run_count, plural(store->run_count, "file", "files"), store->log_changes,
               plural(store->log_changes, "change", "changes"));
    printf(" Type .help for help and .quit to leave.\n");
    if (store->log_dropped > 0)
        printf("%sThe log ended in the middle of a record: %" PRIu64 " bytes were dropped.%s\n",
               color_on(YELLOW), store->log_dropped, color_off());
}

int main(int argc, char **argv) {
    settings_t settings = default_settings;
    const char *folder = NULL;
    bool colors = true;
    disk_t options = {0};
    db_error_t error;
    for (int i = 1; i < argc; i++)
        if (strcmp(argv[i], "--help") == 0) {
            print_usage(stdout);
            return 0;
        }
    if (!take_options(argc, argv, &settings, &folder, &colors, &options.without_sync))
        return 2;
    output_start(colors);
    shell_t shell = {store_open(folder == NULL ? DEFAULT_FOLDER : folder, &settings, &options, &error),
                     false};
    if (shell.store == NULL) {
        fprintf(stderr, "error: %s\n", error.text);
        return 1;
    }
    greet(shell.store);
    bool good = run_shell(&shell);
    if (!store_close(shell.store, &error)) {
        fprintf(stderr, "error: %s\n", error.text);
        good = false;
    }
    return good ? 0 : 1;
}
