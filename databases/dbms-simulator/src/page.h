// What is inside a page, byte by byte. A page is an array of page_size bytes, and the functions of this file
// work on one that is already in memory: none of them reads or writes a file.
//
// Every page starts with the same 16 bytes:
//
//   offset  size  field
//        0     4  CRC-32 of the other bytes of the page
//        4     4  number of the page, so that a page in the wrong place is noticed
//        8     1  type, one of page_type_t
//        9     1  level of a tree page, 0 for a leaf; in a page of rows, 1 when it is in the list of pages
//        with room
//       10     2  count: slots, keys or bytes, according to the type
//       12     4  link: number of another page, or 0 for none
//
// The README has the diagrams.
#ifndef PAGE_H
#define PAGE_H

#include <stdbool.h>
#include <stdint.h>

#define SMALLEST_PAGE 128
#define LARGEST_PAGE 32768
#define PAGE_HEADER 16

typedef enum { PAGE_FILE_HEADER = 1, PAGE_ROWS, PAGE_VALUE, PAGE_LEAF, PAGE_INNER, PAGE_FREE } page_type_t;

// A power of two from SMALLEST_PAGE to LARGEST_PAGE.
bool is_page_size(uint32_t size);

// Fills a page with zeros and writes its type and its number.
void page_start(uint8_t *page, uint32_t page_size, page_type_t type, uint32_t number);

page_type_t page_type(const uint8_t *page);
uint8_t page_level(const uint8_t *page);
void page_set_level(uint8_t *page, uint8_t level);
uint16_t page_count(const uint8_t *page);
void page_set_count(uint8_t *page, uint16_t count);
uint32_t page_link(const uint8_t *page);
void page_set_link(uint8_t *page, uint32_t link);

// The CRC-32 of zlib, PNG and Ethernet.
uint32_t crc32_of(const uint8_t *bytes, uint32_t length);
void page_seal(uint8_t *page, uint32_t page_size, uint32_t number); // writes the number and the CRC

// Checks what can be checked in one page: the CRC, the number, the type, and that everything that the page
// says about itself is inside it. Returns NULL when the page is right, and otherwise what is wrong.
const char *page_problem(const uint8_t *page, uint32_t page_size, uint32_t number);

// A page of rows is a slotted page. After the header come 2 bytes with the place of the first record, and the
// slots, of 4 bytes each: the offset of a record and its length, or two zeros for an empty slot. The slots
// grow to the right and the records grow to the left, from the end of the page. A row is known by its page
// and its slot, so its record can move inside the page.
#define ROWS_SLOTS 18
#define ROWS_SLOT_SIZE 4

void rows_start(uint8_t *page, uint32_t page_size, uint32_t number);

// The longest record that fits in an empty page.
uint32_t rows_longest_record(uint32_t page_size);

// The bytes of the page that neither the header, nor a slot, nor a record uses.
uint32_t rows_free_bytes(const uint8_t *page, uint32_t page_size);

// Puts a record in the page, in the first empty slot or in a new one, and returns its slot, or -1 when it
// does not fit. Joins the free bytes in the middle of the page when only that makes it fit.
int rows_insert(uint8_t *page, uint32_t page_size, const uint8_t *record, uint32_t length);

// Returns the record of a slot and its length, or NULL when the slot is empty or does not exist.
const uint8_t *rows_get(const uint8_t *page, int slot, uint32_t *length);

// Empties a slot and writes zeros over its record. The empty slots at the end of the directory go away.
// Returns false when there is no record.
bool rows_delete(uint8_t *page, uint32_t page_size, int slot);

// A page of a value kept out of the row: count bytes from PAGE_HEADER on, and the link to the next page.
uint32_t value_bytes_per_page(uint32_t page_size);

// A leaf of the tree has count keys of 14 bytes each from PAGE_HEADER on, in ascending order, and the link to
// the leaf on its right. An inner page has a child, and then count pairs of key and child: the keys of the
// child after a key are equal to it or come after it, and those of the child before it come before it.
#define TREE_KEY_SIZE 14
#define TREE_CHILD_SIZE 4
#define TREE_PAIR_SIZE (TREE_KEY_SIZE + TREE_CHILD_SIZE)

uint32_t leaf_most_keys(uint32_t page_size);
uint32_t inner_most_keys(uint32_t page_size);

#endif
