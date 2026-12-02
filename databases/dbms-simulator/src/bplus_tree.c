#include "bplus_tree.h"
#include "bytes.h"
#include <stdlib.h>
#include <string.h>

#define TREE_PAGES (ALLOW(PAGE_LEAF) | ALLOW(PAGE_INNER))

// With at least 2 keys in a page that is not a leaf, 2^32 pages are fewer levels than these.
#define MOST_LEVELS 32

int tree_compare(const tree_key_t *a, const tree_key_t *b) {
    if (a->value != b->value)
        return a->value < b->value ? -1 : 1;
    if (a->page != b->page)
        return a->page < b->page ? -1 : 1;
    return (a->slot > b->slot) - (a->slot < b->slot);
}

// Where the keys and the children of a page are. A leaf has only keys, and an inner page a child before the
// first key and one after each key.
static uint32_t key_offset(const uint8_t *page, int position) {
    if (page_type(page) == PAGE_LEAF)
        return PAGE_HEADER + (uint32_t)position * TREE_KEY_SIZE;
    return PAGE_HEADER + TREE_CHILD_SIZE + (uint32_t)position * TREE_PAIR_SIZE;
}

static uint32_t child_offset(int position) {
    return PAGE_HEADER + (uint32_t)position * TREE_PAIR_SIZE;
}

tree_key_t tree_key_at(const uint8_t *page, int position) {
    const uint8_t *bytes = page + key_offset(page, position);
    return (tree_key_t){get_i64(bytes), get_u32(bytes + 8), get_u16(bytes + 12)};
}

static void put_key(uint8_t *page, int position, const tree_key_t *key) {
    uint8_t *bytes = page + key_offset(page, position);
    put_u64(bytes, (uint64_t)key->value);
    put_u32(bytes + 8, key->page);
    put_u16(bytes + 12, key->slot);
}

uint32_t tree_child_at(const uint8_t *page, int position) {
    return get_u32(page + child_offset(position));
}

static void put_child(uint8_t *page, int position, uint32_t child) {
    put_u32(page + child_offset(position), child);
}

static int most_keys(const paged_file_t *file, const uint8_t *page) {
    return (int)(page_type(page) == PAGE_LEAF ? leaf_most_keys(file->page_size)
                                              : inner_most_keys(file->page_size));
}

static int fewest_keys(const paged_file_t *file, const uint8_t *page) {
    return most_keys(file, page) / 2;
}

uint32_t tree_root(const paged_file_t *file) {
    return get_u32(file->header + HEADER_EXTRA);
}

static void set_root(paged_file_t *file, uint32_t root) {
    put_u32(file->header + HEADER_EXTRA, root);
    file->header_changed = true;
}

bool tree_start(paged_file_t *file, db_error_t *error) {
    uint8_t page[LARGEST_PAGE];
    uint32_t root;
    if (!file_allocate(file, &root, error))
        return false;
    page_start(page, file->page_size, PAGE_LEAF, root);
    set_root(file, root);
    return file_write(file, root, page, error);
}

// How many keys of a page come before key, and, with or_equal, are equal to it too. Binary search.
static int keys_before(const uint8_t *page, const tree_key_t *key, bool or_equal) {
    int first = 0, last = page_count(page);
    while (first < last) {
        int middle = first + (last - first) / 2;
        tree_key_t other = tree_key_at(page, middle);
        int order = tree_compare(&other, key);
        if (order < 0 || (or_equal && order == 0))
            first = middle + 1;
        else
            last = middle;
    }
    return first;
}

// Reads the child of an inner page, and checks that it is one level below.
static bool read_child(paged_file_t *file, const uint8_t *page, int position, uint8_t *child,
                       db_error_t *error) {
    uint32_t number = tree_child_at(page, position);
    if (!file_read(file, number, TREE_PAGES, child, error))
        return false;
    if (page_level(child) + 1 != page_level(page))
        return damaged(file, number, "it is on the wrong level of the tree", error);
    return true;
}

static bool read_root(paged_file_t *file, uint8_t *page, db_error_t *error) {
    if (!file_read(file, tree_root(file), TREE_PAGES, page, error))
        return false;
    if (page_level(page) >= MOST_LEVELS)
        return damaged(file, tree_root(file), "the tree has too many levels", error);
    return true;
}

// Opens a gap for a key at a position, and in an inner page also for the child after it; and closes one. The
// page has room for one key more than it may keep when it is in a buffer with TREE_PAIR_SIZE spare bytes.
static void open_gap(uint8_t *page, int position) {
    uint32_t from = key_offset(page, position), end = key_offset(page, page_count(page));
    uint32_t size = page_type(page) == PAGE_LEAF ? TREE_KEY_SIZE : TREE_PAIR_SIZE;
    memmove(page + from + size, page + from, end - from);
    page_set_count(page, (uint16_t)(page_count(page) + 1));
}

static void close_gap(uint8_t *page, int position) {
    uint32_t from = key_offset(page, position), end = key_offset(page, page_count(page));
    uint32_t size = page_type(page) == PAGE_LEAF ? TREE_KEY_SIZE : TREE_PAIR_SIZE;
    memmove(page + from, page + from + size, end - from - size);
    memset(page + end - size, 0, size);
    page_set_count(page, (uint16_t)(page_count(page) - 1));
}

// What a page tells its parent after a split: a new page on its right, and the key that separates the two.
typedef struct {
    uint32_t right; // 0 when there was no split
    tree_key_t separator;
} split_t;

// Cuts a page that has one key too many. The right half goes to a new page. The first key of the right half
// of a leaf is copied to the parent; the middle key of an inner page moves to it.
static bool split_page(paged_file_t *file, uint8_t *page, uint32_t number, split_t *split,
                       db_error_t *error) {
    uint8_t right[LARGEST_PAGE];
    bool leaf = page_type(page) == PAGE_LEAF;
    int count = page_count(page), kept = leaf ? (count + 1) / 2 : count / 2;
    if (!file_allocate(file, &split->right, error))
        return false;
    page_start(right, file->page_size, page_type(page), split->right);
    page_set_level(right, page_level(page));
    split->separator = tree_key_at(page, kept);
    uint32_t end = key_offset(page, count), from = leaf ? key_offset(page, kept) : child_offset(kept + 1);
    memcpy(right + PAGE_HEADER, page + from, end - from);
    page_set_count(right, (uint16_t)(leaf ? count - kept : count - kept - 1));
    if (leaf) {
        page_set_link(right, page_link(page));
        page_set_link(page, split->right);
    }
    memset(page + key_offset(page, kept), 0, end - key_offset(page, kept));
    page_set_count(page, (uint16_t)kept);
    return file_write(file, split->right, right, error) && file_write(file, number, page, error);
}

static bool insert_below(paged_file_t *file, uint32_t number, uint8_t *page, const tree_key_t *key,
                         split_t *split, db_error_t *error) {
    *split = (split_t){0};
    if (page_type(page) == PAGE_LEAF) {
        int position = keys_before(page, key, false);
        if (position < page_count(page)) {
            tree_key_t next = tree_key_at(page, position);
            if (tree_compare(&next, key) == 0)
                return damaged(file, number, "the row to add to the index is already there", error);
        }
        open_gap(page, position);
        put_key(page, position, key);
    } else {
        uint8_t child[LARGEST_PAGE + TREE_PAIR_SIZE];
        split_t below;
        int position = keys_before(page, key, true);
        if (!read_child(file, page, position, child, error) ||
            !insert_below(file, tree_child_at(page, position), child, key, &below, error))
            return false;
        if (below.right == 0)
            return true;
        open_gap(page, position);
        put_key(page, position, &below.separator);
        put_child(page, position + 1, below.right);
    }
    if (page_count(page) > most_keys(file, page))
        return split_page(file, page, number, split, error);
    return file_write(file, number, page, error);
}

bool tree_insert(paged_file_t *file, const tree_key_t *key, db_error_t *error) {
    uint8_t page[LARGEST_PAGE + TREE_PAIR_SIZE];
    uint32_t old_root = tree_root(file), root;
    split_t split;
    if (!read_root(file, page, error) || !insert_below(file, old_root, page, key, &split, error))
        return false;
    file->items++;
    file->header_changed = true;
    if (split.right == 0)
        return true;
    // The tree grows at the root: the new one has the two halves of the old one as children.
    if (!file_allocate(file, &root, error))
        return false;
    uint8_t level = page_level(page);
    page_start(page, file->page_size, PAGE_INNER, root);
    page_set_level(page, (uint8_t)(level + 1));
    page_set_count(page, 1);
    put_child(page, 0, old_root);
    put_key(page, 0, &split.separator);
    put_child(page, 1, split.right);
    set_root(file, root);
    return file_write(file, root, page, error);
}

// Moves the last key of the left page to the right one, or the first key of the right page to the left one.
// In a leaf the separator becomes the new first key of the right page; in an inner page the separator goes
// down and the key that moves takes its place.
static void borrow_from_left(uint8_t *parent, int separator, uint8_t *left, uint8_t *right) {
    int last = page_count(left) - 1;
    tree_key_t moved = tree_key_at(left, last), down = tree_key_at(parent, separator);
    if (page_type(left) == PAGE_LEAF) {
        open_gap(right, 0);
        put_key(right, 0, &moved);
    } else {
        uint32_t child = tree_child_at(left, last + 1), first = tree_child_at(right, 0);
        open_gap(right, 0);
        put_child(right, 0, child);
        put_key(right, 0, &down);
        put_child(right, 1, first);
    }
    close_gap(left, last);
    put_key(parent, separator, &moved);
}

static void borrow_from_right(uint8_t *parent, int separator, uint8_t *left, uint8_t *right) {
    tree_key_t moved = tree_key_at(right, 0), down = tree_key_at(parent, separator);
    int end = page_count(left);
    open_gap(left, end);
    if (page_type(left) == PAGE_LEAF) {
        put_key(left, end, &moved);
        close_gap(right, 0);
        moved = tree_key_at(right, 0);
    } else {
        put_key(left, end, &down);
        put_child(left, end + 1, tree_child_at(right, 0));
        put_child(right, 0, tree_child_at(right, 1));
        close_gap(right, 0);
    }
    put_key(parent, separator, &moved);
}

// Adds the right page to the end of the left one. The separator goes down between the two in an inner page,
// and goes away in a leaf, since it was only a copy.
static void join_pages(const uint8_t *parent, int separator, uint8_t *left, const uint8_t *right) {
    int count = page_count(left);
    uint32_t bytes = key_offset(right, page_count(right)) - PAGE_HEADER;
    if (page_type(left) == PAGE_LEAF) {
        memcpy(left + key_offset(left, count), right + PAGE_HEADER, bytes);
        page_set_count(left, (uint16_t)(count + page_count(right)));
        page_set_link(left, page_link(right));
    } else {
        tree_key_t down = tree_key_at(parent, separator);
        put_key(left, count, &down);
        memcpy(left + child_offset(count + 1), right + PAGE_HEADER, bytes);
        page_set_count(left, (uint16_t)(count + 1 + page_count(right)));
    }
}

// The child at a position has one key less than the fewest. The sibling on its left, or on its right when it
// is the first child, gives it a key or joins it. The parent changes, and is written by who called.
static bool repair_child(paged_file_t *file, uint8_t *parent, int position, uint8_t *child,
                         db_error_t *error) {
    uint8_t sibling[LARGEST_PAGE + TREE_PAIR_SIZE];
    int separator = position > 0 ? position - 1 : 0;
    bool has_left = position > 0;
    if (!read_child(file, parent, has_left ? position - 1 : 1, sibling, error))
        return false;
    uint8_t *left = has_left ? sibling : child, *right = has_left ? child : sibling;
    uint32_t left_number = tree_child_at(parent, separator),
             right_number = tree_child_at(parent, separator + 1);
    if (page_count(sibling) > fewest_keys(file, sibling)) {
        if (has_left)
            borrow_from_left(parent, separator, left, right);
        else
            borrow_from_right(parent, separator, left, right);
        return file_write(file, left_number, left, error) && file_write(file, right_number, right, error);
    }
    join_pages(parent, separator, left, right);
    close_gap(parent, separator);
    return file_write(file, left_number, left, error) && file_release(file, right_number, error);
}

static bool delete_below(paged_file_t *file, uint32_t number, uint8_t *page, const tree_key_t *key,
                         db_error_t *error) {
    if (page_type(page) == PAGE_LEAF) {
        int position = keys_before(page, key, false);
        tree_key_t found = position < page_count(page) ? tree_key_at(page, position) : (tree_key_t){0};
        if (position == page_count(page) || tree_compare(&found, key) != 0)
            return damaged(file, number, "the row to take out of the index is not there", error);
        close_gap(page, position);
        return file_write(file, number, page, error);
    }
    uint8_t child[LARGEST_PAGE + TREE_PAIR_SIZE];
    int position = keys_before(page, key, true);
    if (!read_child(file, page, position, child, error) ||
        !delete_below(file, tree_child_at(page, position), child, key, error))
        return false;
    if (page_count(child) >= fewest_keys(file, child))
        return true;
    return repair_child(file, page, position, child, error) && file_write(file, number, page, error);
}

bool tree_delete(paged_file_t *file, const tree_key_t *key, db_error_t *error) {
    uint8_t page[LARGEST_PAGE + TREE_PAIR_SIZE];
    uint32_t root = tree_root(file);
    if (!read_root(file, page, error) || !delete_below(file, root, page, key, error))
        return false;
    file->items--;
    file->header_changed = true;
    // The tree shrinks at the root: one without keys has a single child, which becomes the root.
    if (page_type(page) == PAGE_INNER && page_count(page) == 0) {
        set_root(file, tree_child_at(page, 0));
        return file_release(file, root, error);
    }
    return true;
}

bool tree_range(paged_file_t *file, int64_t first, int64_t last, tree_visitor_t visit, void *context,
                db_error_t *error) {
    uint8_t page[LARGEST_PAGE], parent[LARGEST_PAGE];
    if (first > last)
        return true;
    tree_key_t start = {first, 0, 0}, previous = start;
    uint32_t number = tree_root(file);
    if (!read_root(file, page, error))
        return false;
    while (page_type(page) == PAGE_INNER) {
        int position = keys_before(page, &start, true);
        number = tree_child_at(page, position);
        memcpy(parent, page, file->page_size);
        if (!read_child(file, parent, position, page, error))
            return false;
    }
    int position = keys_before(page, &start, false);
    for (;;) {
        for (; position < page_count(page); position++) {
            tree_key_t key = tree_key_at(page, position);
            if (tree_compare(&key, &previous) < 0)
                return damaged(file, number, "its keys are out of order", error);
            if (key.value > last || !visit(&key, context))
                return true;
            previous = key;
        }
        number = page_link(page);
        if (number == 0)
            return true;
        if (!file_read(file, number, ALLOW(PAGE_LEAF), page, error))
            return false;
        if (page_count(page) == 0)
            return damaged(file, number, "it is a leaf without keys", error);
        position = 0;
    }
}

bool tree_level_order(paged_file_t *file, tree_page_visitor_t visit, void *context, db_error_t *error) {
    uint8_t page[LARGEST_PAGE];
    // A page is in the queue once, so the queue never has more pages than the file.
    uint32_t *queue = malloc((size_t)file->page_count * sizeof *queue);
    if (queue == NULL)
        return fail(error, "there is not enough memory to go through the tree");
    uint32_t first = 0, last = 0;
    queue[last++] = tree_root(file);
    bool good = true;
    while (good && first < last) {
        uint32_t number = queue[first++];
        good = file_read(file, number, TREE_PAGES, page, error);
        if (!good)
            break;
        visit(number, page, context);
        for (int i = 0; page_type(page) == PAGE_INNER && i <= page_count(page); i++) {
            if (last == file->page_count) {
                good = damaged(file, number, "the tree has more pages than its file", error);
                break;
            }
            queue[last++] = tree_child_at(page, i);
        }
    }
    free(queue);
    return good;
}

typedef struct {
    uint8_t *used;
    uint64_t keys;
    uint32_t last_leaf; // the leaf before this one, from left to right, and the one it links to
    uint32_t next_leaf;
} checking_t;

// Checks a page and everything below it. low and high are the separators around it, or NULL.
static bool check_below(paged_file_t *file, uint32_t number, const uint8_t *page, const tree_key_t *low,
                        const tree_key_t *high, checking_t *checking, db_error_t *error) {
    if (checking->used[number])
        return damaged(file, number, "it is in the file more than once", error);
    checking->used[number] = 1;
    if (number != tree_root(file) && page_count(page) < fewest_keys(file, page))
        return damaged(file, number, "it has too few keys", error);
    for (int i = 0; i < page_count(page); i++) {
        tree_key_t key = tree_key_at(page, i);
        tree_key_t before = i > 0 ? tree_key_at(page, i - 1) : key;
        if (i > 0 && tree_compare(&before, &key) >= 0)
            return damaged(file, number, "its keys are out of order", error);
        if ((low != NULL && tree_compare(&key, low) < 0) || (high != NULL && tree_compare(&key, high) >= 0))
            return damaged(file, number, "a key is on the wrong side of a separator", error);
    }
    if (page_type(page) == PAGE_LEAF) {
        if (checking->last_leaf != 0 && checking->next_leaf != number)
            return damaged(file, checking->last_leaf, "it does not link to the next leaf", error);
        checking->last_leaf = number;
        checking->next_leaf = page_link(page);
        checking->keys += page_count(page);
        return true;
    }
    for (int i = 0; i <= page_count(page); i++) {
        uint8_t child[LARGEST_PAGE];
        tree_key_t before = i > 0 ? tree_key_at(page, i - 1) : (tree_key_t){0};
        tree_key_t after = i < page_count(page) ? tree_key_at(page, i) : (tree_key_t){0};
        if (!read_child(file, page, i, child, error) ||
            !check_below(file, tree_child_at(page, i), child, i > 0 ? &before : low,
                         i < page_count(page) ? &after : high, checking, error))
            return false;
    }
    return true;
}

bool tree_check(paged_file_t *file, uint8_t *used, db_error_t *error) {
    uint8_t page[LARGEST_PAGE];
    checking_t checking = {.used = used};
    if (!read_root(file, page, error) ||
        !check_below(file, tree_root(file), page, NULL, NULL, &checking, error))
        return false;
    if (checking.next_leaf != 0)
        return damaged(file, checking.last_leaf, "the last leaf links to another one", error);
    if (checking.keys != file->items)
        return damaged(file, 0, "it has another number of keys than the header says", error);
    return true;
}
