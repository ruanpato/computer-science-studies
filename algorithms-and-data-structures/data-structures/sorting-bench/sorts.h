// The sorts that the bench compares, all with the signature of qsort(): an array of count items of item_size
// bytes, sorted in place, in the order of a comparison function that returns a negative number when the first
// item goes before the second one, 0 when neither goes first and a positive number when it goes after.
// heap_sort(), of ../heap/heap.h, and qsort() itself have the same signature.
#ifndef SORTS_H
#define SORTS_H

#include <stddef.h>

typedef int (*sort_compare_t)(const void *first, const void *second);
typedef void (*sort_t)(void *items, size_t count, size_t item_size, sort_compare_t compare);

// Each item moves back past the larger ones before it. Stable. O(n) on sorted items and O(n^2) on the others.
void insertion_sort(void *items, size_t count, size_t item_size, sort_compare_t compare);

// The same sort, with a binary search for the place of each item. Stable. O(n log n) comparisons and O(n^2)
// moves.
void binary_insertion_sort(void *items, size_t count, size_t item_size, sort_compare_t compare);

// The smallest item that is left goes to each position. Not stable. O(n^2) comparisons and O(n) moves,
// always.
void selection_sort(void *items, size_t count, size_t item_size, sort_compare_t compare);

// Sorts each half and merges them, with an array of count items besides the one to sort. Stable. O(n log n)
// always. Without memory for that array, it sorts by insertion_sort(), which is stable too.
void merge_sort(void *items, size_t count, size_t item_size, sort_compare_t compare);

// Splits the items around the last one and sorts each side. Not stable. O(n log n) comparisons on average for
// items in random order. On items already in order, and on many equal ones, O(n^2) comparisons and as many
// calls inside each other as there are items, which can be more than the stack holds.
void quick_sort(void *items, size_t count, size_t item_size, sort_compare_t compare);

// The two sorts of ../sorting/product_sorting.c, as they are: they sort a doubly linked list of products by
// their code, relinking the nodes. These two functions copy the items to such a list, sort it and copy them
// back. An item has up to 200 bytes and starts with its key, an int, which is the only thing that the
// comparison function may look at: it is called with the addresses of two keys. Without memory for the list,
// the items stay as they are. Stable and not stable, like the two sorts above. O(n^2) always.
void list_insertion_sort(void *items, size_t count, size_t item_size, sort_compare_t compare);
void list_selection_sort(void *items, size_t count, size_t item_size, sort_compare_t compare);

#endif
