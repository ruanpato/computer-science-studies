#include "memory.h"
#include "../cpu-scheduling/support.h"
#include <stdlib.h>
#include <string.h>

// ---------------------------------------------------------------- policies

static int next_use(const struct memory *memory, int frame) {
    return memory->next_uses[memory->frames[frame].used];
}

static int choose_first_loaded(struct memory *memory) {
    int victim = 0;
    for (int i = 1; i < memory->frame_count; i++)
        if (memory->frames[i].loaded < memory->frames[victim].loaded)
            victim = i;
    return victim;
}

static int choose_least_recently_used(struct memory *memory) {
    int victim = 0;
    for (int i = 1; i < memory->frame_count; i++)
        if (memory->frames[i].used < memory->frames[victim].used)
            victim = i;
    return victim;
}

static int choose_farthest_use(struct memory *memory) {
    int victim = 0;
    for (int i = 1; i < memory->frame_count; i++)
        if (next_use(memory, i) > next_use(memory, victim))
            victim = i;
    return victim;
}

// The hand clears each bit that is set and stops at the first one that is not. After at most one turn there
// is one.
static int choose_with_clock(struct memory *memory) {
    while (memory->frames[memory->hand].referenced) {
        memory->frames[memory->hand].referenced = false;
        memory->hand = (memory->hand + 1) % memory->frame_count;
    }
    int victim = memory->hand;
    memory->hand = (memory->hand + 1) % memory->frame_count;
    return victim;
}

static void explain_loaded(const struct memory *memory, int victim, char *text, size_t size) {
    snprintf(text, size, "in memory since reference %d", memory->frames[victim].loaded + 1);
}

static void explain_used(const struct memory *memory, int victim, char *text, size_t size) {
    snprintf(text, size, "last used at reference %d", memory->frames[victim].used + 1);
}

static void explain_next_use(const struct memory *memory, int victim, char *text, size_t size) {
    if (next_use(memory, victim) == memory->string->count)
        snprintf(text, size, "never used again");
    else
        snprintf(text, size, "not used again until reference %d", next_use(memory, victim) + 1);
}

static void explain_clock(const struct memory *memory, int victim, char *text, size_t size) {
    (void)memory;
    (void)victim;
    snprintf(text, size, "not used since the hand last passed");
}

const struct policy policies[] = {
    {"fifo", "first in, first out", "the page that has been in memory the longest", choose_first_loaded,
     explain_loaded},
    {"lru", "least recently used", "the page that has not been used for the longest",
     choose_least_recently_used, explain_used},
    {"optimal", "optimal", "the page whose next use is the farthest, which takes knowing the future",
     choose_farthest_use, explain_next_use},
    {"clock", "clock, or second chance", "the first page, in a circle, not used since the hand last passed",
     choose_with_clock, explain_clock},
};
const int policy_count = sizeof policies / sizeof policies[0];

const struct policy *find_policy(const char *name) {
    for (int i = 0; i < policy_count; i++)
        if (strcmp(policies[i].name, name) == 0)
            return &policies[i];
    return NULL;
}

// ---------------------------------------------------------------- demand paging

// For each reference, the next one to the same page, or the count when there is none.
static int *find_next_uses(const struct reference_string *string) {
    int *next_uses = resize_array(NULL, (size_t)string->count, sizeof *next_uses);
    int *seen = resize_array(NULL, (size_t)string->distinct, sizeof *seen);
    for (int i = 0; i < string->distinct; i++)
        seen[i] = string->count;
    for (int i = string->count - 1; i >= 0; i--) {
        next_uses[i] = seen[string->indexes[i]];
        seen[string->indexes[i]] = i;
    }
    free(seen);
    return next_uses;
}

// Brings the page of the current reference in, over another one if there is no free frame.
static void load_page(struct memory *memory, const struct policy *policy, int *places, struct step *step) {
    if (memory->occupied < memory->frame_count) {
        step->frame = memory->occupied++;
    } else {
        step->frame = policy->choose_victim(memory);
        struct frame *victim = &memory->frames[step->frame];
        policy->explain(memory, step->frame, step->why, sizeof step->why);
        step->evicted = memory->string->pages[victim->used];
        places[victim->index] = -1;
    }
    int index = memory->string->indexes[memory->now];
    memory->frames[step->frame] = (struct frame){.index = index, .loaded = memory->now};
    places[index] = step->frame;
}

int count_faults(const struct reference_string *string, const struct policy *policy, int frames,
                 const struct observer *observer) {
    int *next_uses = find_next_uses(string), faults = 0;
    int *places =
        resize_array(NULL, (size_t)string->distinct, sizeof *places); // the page table: frames, or -1
    struct memory memory = {.string = string, .next_uses = next_uses, .frame_count = frames};
    memory.frames = resize_array(NULL, (size_t)frames, sizeof *memory.frames);
    for (int i = 0; i < string->distinct; i++)
        places[i] = -1;
    for (int i = 0; i < frames; i++)
        memory.frames[i] = (struct frame){.index = -1};
    for (; memory.now < string->count; memory.now++) {
        struct step step = {.frame = places[string->indexes[memory.now]], .evicted = -1};
        step.fault = step.frame < 0;
        if (step.fault) {
            faults++;
            load_page(&memory, policy, places, &step);
        }
        memory.frames[step.frame].used = memory.now;
        memory.frames[step.frame].referenced = true;
        if (observer != NULL)
            observer->step(observer->context, &memory, &step);
    }
    free(memory.frames);
    free(places);
    free(next_uses);
    return faults;
}

// ---------------------------------------------------------------- the working set

struct working_set follow_working_set(const struct reference_string *string, int window) {
    int *next_uses = find_next_uses(string), size = 0;
    long long sizes = 0;
    struct working_set result = {.faults = 0};
    // A page enters at a fault and leaves when its last use is `window` references behind. At that moment,
    // the reference that goes out of the window is the last one to its page when the next one is still to
    // come.
    bool *present = resize_array(NULL, (size_t)string->distinct, sizeof *present);
    memset(present, 0, (size_t)string->distinct * sizeof *present);
    for (int now = 0; now < string->count; now++) {
        int index = string->indexes[now], leaving = now - window;
        if (!present[index]) {
            present[index] = true;
            result.faults++;
            size++;
        }
        if (leaving >= 0 && next_uses[leaving] > now) {
            present[string->indexes[leaving]] = false;
            size--;
        }
        sizes += size;
        if (size > result.largest_size)
            result.largest_size = size;
    }
    result.mean_size = (double)sizes / string->count;
    free(present);
    free(next_uses);
    return result;
}
