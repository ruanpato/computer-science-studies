// The store that the tests compare with: a fixed set of keys in order, and what each one has now. A value is
// known by its number and its length, and its bytes come from them, so that a state is small to copy.
#ifndef MODEL_H
#define MODEL_H

#include "check.h"
#include "store.h"

enum { KEYS = 120 };

typedef struct {
    uint32_t value, length; // value 0 for a key that is not there
} cell_t;

typedef struct {
    cell_t cells[KEYS];
} state_t;

static uint8_t key_bytes[KEYS][32];
static slice_t keys[KEYS];

static int compare_slices(const void *a, const void *b) {
    return compare_keys(*(const slice_t *)a, *(const slice_t *)b);
}

// Random keys of up to longest bytes, with many that are the beginning of others, and with zeros and bytes
// over 127 in them. They are different, and in order.
static inline void make_keys(uint32_t longest) {
    static const uint8_t letters[] = {0, 1, 'a', 'b', 127, 128, 255};
    for (int i = 0; i < KEYS; i++) {
        bool again;
        do {
            keys[i] = (slice_t){key_bytes[i], 1 + (uint32_t)random_below((int)longest)};
            for (uint32_t j = 0; j < keys[i].length; j++)
                key_bytes[i][j] = letters[random_below(sizeof letters)];
            again = false;
            for (int j = 0; j < i; j++)
                again = again || compare_keys(keys[i], keys[j]) == 0;
        } while (again);
    }
    qsort(keys, KEYS, sizeof keys[0], compare_slices);
}

static inline uint8_t *value_bytes(cell_t cell) {
    uint8_t *bytes = malloc((size_t)cell.length + 1);
    for (uint32_t i = 0; i < cell.length; i++)
        bytes[i] = (uint8_t)((cell.value * 2654435761u + i * 40503u) >> 13);
    return bytes;
}

static inline bool same_value(slice_t value, cell_t cell) {
    uint8_t *bytes = value_bytes(cell);
    bool same = value.length == cell.length && memcmp(bytes, value.bytes, cell.length) == 0;
    free(bytes);
    return same;
}

// A random change, also made in the state. The caller frees the bytes of the value, which may be NULL.
static inline entry_t random_change(state_t *state, uint32_t longest_value) {
    static uint32_t last_value;
    int key = random_below(KEYS);
    entry_t change = {.key = keys[key], .deleted = random_below(4) == 0};
    state->cells[key] = (cell_t){0};
    if (!change.deleted) {
        uint32_t length = (uint32_t)random_below((int)longest_value + 1);
        if (random_below(3) > 0)
            length /= 8;
        state->cells[key] = (cell_t){++last_value, length};
        change.value = (slice_t){value_bytes(state->cells[key]), length};
    }
    return change;
}

typedef struct {
    const state_t *state;
    int next, end;
    bool same;
} walk_t;

static bool compare_next(const entry_t *entry, void *context) {
    walk_t *walk = context;
    while (walk->next < walk->end && walk->state->cells[walk->next].value == 0)
        walk->next++;
    walk->same = walk->next < walk->end && compare_keys(entry->key, keys[walk->next]) == 0 &&
                 same_value(entry->value, walk->state->cells[walk->next]);
    walk->next++;
    return walk->same;
}

// Whether the store has exactly the keys from first to last - 1 of the state, as a range scan sees them.
static inline bool same_range(store_t *store, const state_t *state, int first, int last, db_error_t *error) {
    walk_t walk = {state, first, last, true};
    bool good = store_scan(store, first == 0 ? (slice_t){0} : keys[first],
                           last == KEYS ? (slice_t){0} : keys[last], compare_next, &walk, error);
    while (walk.next < last && state->cells[walk.next].value == 0)
        walk.next++;
    return good && walk.same && walk.next >= last;
}

static inline bool same_lookup(store_t *store, const state_t *state, int key, db_error_t *error) {
    buffer_t buffer = {0};
    slice_t value;
    bool found, good = store_get(store, keys[key], &buffer, &value, &found, NULL, NULL, error);
    good =
        good && found == (state->cells[key].value != 0) && (!found || same_value(value, state->cells[key]));
    buffer_free(&buffer);
    return good;
}

// Whether the store and the state agree, by every way of asking.
static inline bool same_state(store_t *store, const state_t *state, db_error_t *error) {
    bool same = same_range(store, state, 0, KEYS, error);
    for (int i = 0; i < KEYS && same; i++)
        same = same_lookup(store, state, i, error);
    return same;
}

#endif
