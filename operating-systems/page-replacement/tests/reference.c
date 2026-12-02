#include "reference.h"
#include "../../cpu-scheduling/support.h"
#include <stdlib.h>
#include <string.h>

// ---------------------------------------------------------------- the policies, with lists

struct list {
    int *pages;
    bool *marks; // of the clock
    int length;
};

static int find(const struct list *list, int page) {
    for (int i = 0; i < list->length; i++)
        if (list->pages[i] == page)
            return i;
    return -1;
}

// The pages after the one removed move one place towards the front.
static void remove_place(struct list *list, int place) {
    list->length--;
    for (int i = place; i < list->length; i++) {
        list->pages[i] = list->pages[i + 1];
        list->marks[i] = list->marks[i + 1];
    }
}

static void append(struct list *list, int page) {
    list->pages[list->length] = page;
    list->marks[list->length++] = true;
}

static int distance_to_next_use(const struct reference_string *string, int now, int page) {
    for (int i = now + 1; i < string->count; i++)
        if (string->pages[i] == page)
            return i;
    return string->count;
}

static int find_farthest(const struct reference_string *string, int now, const struct list *list) {
    int farthest = 0;
    for (int i = 1; i < list->length; i++)
        if (distance_to_next_use(string, now, list->pages[i]) >
            distance_to_next_use(string, now, list->pages[farthest]))
            farthest = i;
    return farthest;
}

// The clock as a queue, which is how the second chance is also described: a marked page at the front loses
// its mark and goes to the back, and the first page without a mark leaves.
static void give_second_chances(struct list *list) {
    while (list->marks[0]) {
        int page = list->pages[0];
        remove_place(list, 0);
        append(list, page);
        list->marks[list->length - 1] = false;
    }
    remove_place(list, 0);
}

int count_faults_with_lists(const struct reference_string *string, const char *policy, int frames) {
    struct list list = {resize_array(NULL, (size_t)frames, sizeof(int)),
                        resize_array(NULL, (size_t)frames, sizeof(bool)), 0};
    int faults = 0;
    for (int now = 0; now < string->count; now++) {
        int page = string->pages[now], place = find(&list, page);
        if (place >= 0) {
            list.marks[place] = true;
            if (strcmp(policy, "lru") == 0) { // the list goes from the oldest use to the newest
                remove_place(&list, place);
                append(&list, page);
            }
            continue;
        }
        faults++;
        if (list.length == frames) {
            if (strcmp(policy, "clock") == 0)
                give_second_chances(&list);
            else if (strcmp(policy, "optimal") == 0)
                remove_place(&list, find_farthest(string, now, &list));
            else
                remove_place(&list, 0);
        }
        append(&list, page);
    }
    free(list.pages);
    free(list.marks);
    return faults;
}

// ---------------------------------------------------------------- distances and windows

// The different pages from reference `first` to reference `last`.
static int count_distinct(const struct reference_string *string, int first, int last) {
    int distinct = 0;
    for (int i = first; i <= last; i++) {
        int earlier = first;
        while (string->pages[earlier] != string->pages[i])
            earlier++;
        distinct += earlier == i;
    }
    return distinct;
}

// The last reference to the same page before this one, or -1.
static int find_previous_use(const struct reference_string *string, int now) {
    int previous = now - 1;
    while (previous >= 0 && string->pages[previous] != string->pages[now])
        previous--;
    return previous;
}

int count_faults_by_distance(const struct reference_string *string, int frames) {
    int faults = 0;
    for (int now = 0; now < string->count; now++) {
        int previous = find_previous_use(string, now);
        faults += previous < 0 || count_distinct(string, previous + 1, now - 1) >= frames;
    }
    return faults;
}

int count_working_set_faults(const struct reference_string *string, int window, double *mean_size) {
    int faults = 0;
    long long sizes = 0;
    for (int now = 0; now < string->count; now++) {
        int previous = find_previous_use(string, now);
        faults += previous < 0 || now - previous > window;
        sizes += count_distinct(string, now - window + 1 > 0 ? now - window + 1 : 0, now);
    }
    *mean_size = (double)sizes / string->count;
    return faults;
}

// ---------------------------------------------------------------- every choice

// The fewest faults from reference `now` on, with this set of pages in memory: bit i stands for the i-th
// page.
static int search(const struct reference_string *string, int frames, int now, unsigned int memory,
                  int loaded) {
    while (now < string->count && (memory >> string->indexes[now] & 1) != 0)
        now++;
    if (now == string->count)
        return 0;
    unsigned int page = 1U << string->indexes[now];
    if (loaded < frames)
        return 1 + search(string, frames, now + 1, memory | page, loaded + 1);
    int fewest = string->count;
    for (int i = 0; i < string->distinct; i++)
        if ((memory >> i & 1) != 0) {
            int faults = search(string, frames, now + 1, (memory & ~(1U << i)) | page, loaded);
            if (faults < fewest)
                fewest = faults;
        }
    return 1 + fewest;
}

int count_fewest_faults(const struct reference_string *string, int frames) {
    return search(string, frames, 0, 0, 0);
}
