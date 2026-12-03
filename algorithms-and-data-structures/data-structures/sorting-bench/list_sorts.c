// The sorts of ../sorting/product_sorting.c behind the signature of the others. The program is included here
// as it is, with its functions renamed where the names clash and with the question that a sort asks, which
// field to sort by, answered with the code.
//
// The program compares the codes of two nodes with < and >, and not with a function. This file is built with
// -fsanitize-coverage=trace-cmp, which makes the compiler call a function before each comparison of two
// numbers, with the numbers. That function is here, and it calls the comparison function of the caller, so
// the comparisons of the list are counted where those of the other sorts are.
#include "sorts.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define main product_sorting_main
#define insertion_sort product_insertion_sort
#define selection_sort product_selection_sort
#define printf(...) ((void)0)
#define scanf(format, target) ((void)(*(target) = 0))
#include "../sorting/product_sorting.c"
#undef main
#undef insertion_sort
#undef selection_sort
#undef printf
#undef scanf

static sort_compare_t traced; // the comparison function of the sort that is running, or NULL

// The compiler calls these by name: the first for two variables of 4 bytes, which in the two sorts are always
// the codes of two nodes, and the others for the remaining comparisons of this file.
void __sanitizer_cov_trace_cmp4(uint32_t first, uint32_t second);
void __sanitizer_cov_trace_const_cmp4(uint32_t first, uint32_t second);
void __sanitizer_cov_trace_cmp8(uint64_t first, uint64_t second);
void __sanitizer_cov_trace_const_cmp8(uint64_t first, uint64_t second);
void __sanitizer_cov_trace_cmpf(float first, float second);
void __sanitizer_cov_trace_switch(uint64_t value, void *cases);

void __sanitizer_cov_trace_cmp4(uint32_t first, uint32_t second) {
    int keys[] = {(int)first, (int)second};
    if (traced != NULL)
        traced(&keys[0], &keys[1]);
}

void __sanitizer_cov_trace_const_cmp4(uint32_t first, uint32_t second) {
    (void)first, (void)second;
}

void __sanitizer_cov_trace_cmp8(uint64_t first, uint64_t second) {
    (void)first, (void)second;
}

void __sanitizer_cov_trace_const_cmp8(uint64_t first, uint64_t second) {
    (void)first, (void)second;
}

void __sanitizer_cov_trace_cmpf(float first, float second) {
    (void)first, (void)second;
}

void __sanitizer_cov_trace_switch(uint64_t value, void *cases) {
    (void)value, (void)cases;
}

// Puts a copy of the item at the end of the list, with its key as the code and its bytes as the name.
static node_t *append(list_t *list, const void *item, size_t item_size) {
    node_t *node = malloc(sizeof *node);
    if (node == NULL)
        return NULL;
    memcpy(&node->info.code, item, sizeof node->info.code);
    memcpy(node->info.name, item, item_size);
    node->prev = list->last;
    node->next = NULL;
    if (list->last == NULL)
        list->first = node;
    else
        list->last->next = node;
    list->last = node;
    list->item_count++;
    return node;
}

static void sort_as_list(int (*sort)(list_t *), void *items, size_t count, size_t item_size,
                         sort_compare_t compare) {
    list_t *list = malloc(sizeof *list);
    if (list == NULL)
        return;
    *list = (list_t){0, NULL, NULL};
    unsigned char *item = items;
    size_t copied = 0;
    while (copied < count && append(list, item + copied * item_size, item_size) != NULL)
        copied++;
    if (copied == count) {
        traced = compare;
        sort(list);
        traced = NULL;
        for (const node_t *node = list->first; node != NULL; node = node->next, item += item_size)
            memcpy(item, node->info.name, item_size);
    }
    destroy_list(list);
}

void list_insertion_sort(void *items, size_t count, size_t item_size, sort_compare_t compare) {
    sort_as_list(product_insertion_sort, items, count, item_size, compare);
}

void list_selection_sort(void *items, size_t count, size_t item_size, sort_compare_t compare) {
    sort_as_list(product_selection_sort, items, count, item_size, compare);
}
