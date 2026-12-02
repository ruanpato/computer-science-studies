// Tests of the B+ tree in a file, with small pages so that it splits and joins all the time. The reference is
// the B-tree of data-structures/b-tree, in memory, whose keys are single numbers; a sorted array is the
// reference for keys with the same value.
#include "../../../algorithms-and-data-structures/data-structures/b-tree/b_tree.h"
#include "../src/bplus_tree.h"
#include "../src/bytes.h"
#include "check.h"
#include <unistd.h>

static db_error_t error;
static char path[512];

static void open_new_tree(paged_file_t *file, uint32_t page_size, int cache_size) {
    unlink(path);
    page_cache_t *cache = cache_create(cache_size);
    CHECK_GOOD(file_create(file, path, FILE_INDEX, page_size, cache, &error));
    CHECK_GOOD(tree_start(file, &error));
}

static void close_tree(paged_file_t *file) {
    page_cache_t *cache = file->cache;
    file_close(file);
    cache_destroy(cache);
}

static bool check(paged_file_t *file) {
    uint8_t *used = calloc(file->page_count, 1);
    bool good = tree_check(file, used, &error);
    free(used);
    return good;
}

// What a range found.
typedef struct {
    tree_key_t keys[4096];
    int count;
} found_t;

static bool remember_key(const tree_key_t *key, void *context) {
    found_t *found = context;
    if (found->count < 4096)
        found->keys[found->count++] = *key;
    return true;
}

typedef struct {
    const found_t *found;
    int position;
} comparison_with_found_t;

static void compare_entry(const b_tree_entry_t *entry, void *context) {
    comparison_with_found_t *comparison = context;
    const found_t *found = comparison->found;
    int i = comparison->position++;
    CHECK(i < found->count && found->keys[i].value == entry->key && found->keys[i].page == entry->value);
}

static void test_against_b_tree(uint32_t page_size, int cache_size, int steps, int key_limit) {
    paged_file_t file;
    open_new_tree(&file, page_size, cache_size);
    b_tree_t *reference = b_tree_create(2);
    static found_t found;
    for (int step = 0; step < steps; step++) {
        int key = random_below(key_limit) - key_limit / 2;
        uint64_t row;
        tree_key_t entry = {key, 1 + (uint32_t)random_below(1000000), 3};
        bool growing = step / 1000 % 2 == 0;
        if (b_tree_search(reference, key, &row, NULL)) {
            if (growing && random_below(4) != 0)
                continue;
            entry.page = (uint32_t)row;
            CHECK_GOOD(tree_delete(&file, &entry, &error));
            b_tree_remove(reference, key);
        } else if (growing || random_below(4) == 0) {
            CHECK_GOOD(tree_insert(&file, &entry, &error));
            b_tree_insert(reference, key, entry.page);
        }
        CHECK_GOOD(check(&file));
        int first = random_below(key_limit) - key_limit / 2, last = first + random_below(key_limit / 4 + 1);
        comparison_with_found_t comparison = {&found, 0};
        found.count = 0;
        CHECK_GOOD(tree_range(&file, first, last, remember_key, &found, &error));
        b_tree_range(reference, first, last, compare_entry, &comparison);
        CHECK(comparison.position == found.count);
        CHECK(file.items == b_tree_stats(reference).keys);
        if (failures > 0)
            break;
    }
    b_tree_destroy(reference);
    close_tree(&file);
}

// Few values and many places, so that the rows with one value take several leaves.
static void test_same_values(uint32_t page_size) {
    static tree_key_t sorted[2000];
    static found_t found;
    int count = 0;
    paged_file_t file;
    open_new_tree(&file, page_size, 8);
    for (int step = 0; step < 4000; step++) {
        tree_key_t key = {random_below(5), 1 + (uint32_t)random_below(40), (uint16_t)random_below(8)};
        int position = 0;
        while (position < count && tree_compare(&sorted[position], &key) < 0)
            position++;
        bool there = position < count && tree_compare(&sorted[position], &key) == 0;
        if (there) {
            CHECK_GOOD(tree_delete(&file, &key, &error));
            memmove(sorted + position, sorted + position + 1, (size_t)(--count - position) * sizeof key);
        } else {
            CHECK_GOOD(tree_insert(&file, &key, &error));
            memmove(sorted + position + 1, sorted + position, (size_t)(count++ - position) * sizeof key);
            sorted[position] = key;
        }
        CHECK_GOOD(check(&file));
        int value = random_below(5), expected = 0;
        while (expected < count && sorted[expected].value < value)
            expected++;
        found.count = 0;
        CHECK_GOOD(tree_range(&file, value, value, remember_key, &found, &error));
        for (int i = 0; i < found.count; i++)
            CHECK(expected + i < count && tree_compare(&found.keys[i], &sorted[expected + i]) == 0);
        CHECK(expected + found.count == count || sorted[expected + found.count].value > value);
        if (failures > 0)
            break;
    }
    close_tree(&file);
}

// Fills a tree, empties it, and fills it again: the second time, every page comes from the list of free
// pages.
static void test_empty_again(void) {
    paged_file_t file;
    open_new_tree(&file, SMALLEST_PAGE, 4);
    uint32_t pages = 0;
    for (int time = 0; time < 3; time++) {
        for (int i = 0; i < 1000; i++)
            CHECK_GOOD(tree_insert(&file, &(tree_key_t){i, 1, 1}, &error));
        CHECK(time == 0 || file.page_count == pages);
        pages = file.page_count;
        for (int i = 999; i >= 0; i--)
            CHECK_GOOD(tree_delete(&file, &(tree_key_t){i, 1, 1}, &error));
        CHECK(file.items == 0);
        CHECK_GOOD(check(&file));
    }
    close_tree(&file);
    pass("a tree that is filled again uses the pages that it gave back");
}

// A search reads one page for each level, and a tree of n keys has at most 1 + log(n / fewest) levels, with
// the logarithm in the base of the fewest children of an inner page.
static void test_reads(void) {
    paged_file_t file;
    open_new_tree(&file, 256, 16);
    uint8_t root[LARGEST_PAGE];
    static found_t found;
    for (int i = 0; i < 5000; i++)
        CHECK_GOOD(tree_insert(&file, &(tree_key_t){i * 7919 % 5000, 1, 1}, &error));
    CHECK_GOOD(file_flush(&file, &error));
    CHECK_GOOD(file_read(&file, tree_root(&file), ALLOW(PAGE_INNER), root, &error));
    unsigned levels = page_level(root) + 1u, most_levels = 1;
    uint32_t fewest = leaf_most_keys(256) / 2, children = inner_most_keys(256) / 2 + 1;
    for (uint32_t keys = 2 * fewest; keys <= 5000; keys *= children)
        most_levels++;
    CHECK(levels > 2 && levels <= most_levels);
    int one_more = 0;
    for (int value = 0; value < 5000; value += 13) {
        cache_empty(file.cache);
        file.counts = (page_counts_t){0};
        found.count = 0;
        CHECK_GOOD(tree_range(&file, value, value, remember_key, &found, &error));
        CHECK(found.count == 1 && found.keys[0].value == value);
        CHECK(file.counts.reads == levels || file.counts.reads == levels + 1);
        one_more += file.counts.reads == levels + 1;
    }
    CHECK(one_more < 5000 / 13 / 4);
    close_tree(&file);
    pass("a search reads a page of each level, and one leaf more only when the value is at the border of its "
         "leaf");
}

// Changes a page of a right tree, and expects the check to notice it. Returns whether it did.
typedef void (*breaker_t)(uint8_t *page);

static void swap_keys(uint8_t *page) {
    uint8_t key[TREE_KEY_SIZE];
    memcpy(key, page + PAGE_HEADER, sizeof key);
    memcpy(page + PAGE_HEADER, page + PAGE_HEADER + TREE_KEY_SIZE, sizeof key);
    memcpy(page + PAGE_HEADER + TREE_KEY_SIZE, key, sizeof key);
}

static void take_keys_out(uint8_t *page) {
    page_set_count(page, 1);
}

static void cut_link(uint8_t *page) {
    page_set_link(page, 0);
}

static void move_first_key_back(uint8_t *page) {
    put_u64(page + PAGE_HEADER, (uint64_t)INT64_MIN);
}

static bool notices(breaker_t breaker) {
    uint8_t page[LARGEST_PAGE];
    paged_file_t file;
    open_new_tree(&file, SMALLEST_PAGE, 64);
    for (int i = 0; i < 60; i++)
        CHECK_GOOD(tree_insert(&file, &(tree_key_t){i, 1, 1}, &error));
    CHECK_GOOD(check(&file));
    uint32_t number = 2; // the leaf on the right of the first split
    CHECK_GOOD(file_read(&file, number, ALLOW(PAGE_LEAF), page, &error));
    breaker(page);
    CHECK_GOOD(file_write(&file, number, page, &error));
    bool noticed = !check(&file);
    close_tree(&file);
    return noticed;
}

static void test_the_check(void) {
    CHECK(notices(swap_keys));
    CHECK(notices(take_keys_out));
    CHECK(notices(cut_link));
    CHECK(notices(move_first_key_back));
    paged_file_t file;
    open_new_tree(&file, SMALLEST_PAGE, 64);
    CHECK_GOOD(tree_insert(&file, &(tree_key_t){1, 1, 1}, &error));
    CHECK(!tree_insert(&file, &(tree_key_t){1, 1, 1}, &error));
    CHECK(!tree_delete(&file, &(tree_key_t){2, 1, 1}, &error));
    close_tree(&file);
    pass("the check notices keys out of order, missing keys, a cut link and a key on the wrong side");
}

int main(void) {
    const char *folder = getenv("TMPDIR");
    snprintf(path, sizeof path, "%s/tree_test_%ld.index", folder == NULL ? "/tmp" : folder, (long)getpid());
    test_against_b_tree(128, 1, 4000, 400);
    test_against_b_tree(128, 16, 4000, 2000);
    test_against_b_tree(256, 16, 4000, 1000);
    test_against_b_tree(1024, 16, 4000, 4000);
    pass("16,000 random insertions and deletions keep the rules, and each range has what the B-tree has");
    test_same_values(128);
    test_same_values(256);
    pass("many rows with the same value are all found, in the order of their places");
    test_empty_again();
    test_reads();
    test_the_check();
    unlink(path);
    return failures == 0 ? 0 : 1;
}
