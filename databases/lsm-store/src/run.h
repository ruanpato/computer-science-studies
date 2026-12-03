// A sorted file, or run: the entries of one memtable, or of many that were merged, in the order of their
// keys. It is written once, from its beginning to its end, and never changes.
//
// It is an array of pages of the same size, with the 16 bytes at the beginning of each page that the files of
// the DBMS simulator have (dbms-simulator/src/page.h): the checksum, the number of the page, its type, a
// count and a link.
//
//   pages        type  content
//   the first       7  the entries, one after the other. The count is how many, and an entry does not cross
//                      pages. One that does not fit in a page is alone in its own, and the link is the page
//                      where it continues
//    among them     8  more bytes of a long entry. The count is how many, and the link is the next page, or 0
//   then            9  the sparse index: for each page of type 7, its number (4 bytes), and the length
//                      (2 bytes) and the bytes of its first key
//   then           10  the Bloom filter, when the store has one: count bytes of it
//   the last       11  the footer
//
//   offset  size  field of the footer
//       16     8  the letters LSMSORTD
//       24     1  version of the format, 1
//       25     1  hash functions of the filter, 0 without one
//       26     2  page size
//       28     4  pages of types 7 and 8
//       32     4  pages of the index
//       36     4  pages of the filter
//       40     8  entries, tombstones included
//       48     8  tombstones
//       56     8  bits of the filter
//       64     8  bytes of the entries
//       72     4  number of the file, the one in its name
//       76     2  length of the last key
//       78        the last key
//
// The index, the filter and the footer are read when the file opens, and stay in memory. Finding a key reads
// one page, or none.
#ifndef RUN_H
#define RUN_H

#include "bloom.h"
#include "disk.h"
#include "entry.h"

// A key takes up to a quarter of a page, so that each page of the index has a few of them.
uint32_t longest_key(uint32_t page_size);

typedef struct {
    slice_t key; // the first one of the page
    uint32_t page;
} index_entry_t;

typedef struct {
    disk_file_t file;
    uint32_t number, page_size;
    uint32_t level;                                  // where the store has it; the file does not say
    uint32_t entry_pages, index_pages, filter_pages; // and one more page, the footer
    uint64_t entries, tombstones, bytes;
    index_entry_t *index;
    uint32_t index_count;
    uint8_t *keys; // the pages of the index, where its keys are
    buffer_t last;
    slice_t last_key;
    bloom_t filter;
} run_t;

void run_name(uint32_t number, char name[LONGEST_FILE_NAME + 1]);
uint32_t run_pages(const run_t *run);
uint64_t run_memory(const run_t *run); // bytes of the index and of the filter

// Opens a file, and reads what stays in memory. NULL with an error when it is not right.
run_t *run_open(disk_t *disk, uint32_t number, uint32_t page_size, uint32_t pages, db_error_t *error);
void run_close(run_t *run);

// What the file can say about a key without reading a page.
typedef enum { KEY_OUTSIDE, KEY_REFUSED, KEY_POSSIBLE } guess_t;
guess_t run_guess(const run_t *run, slice_t key);

// Looks for a key in its page. *found says whether the file has it, and then the entry points to the bytes of
// the buffer, which belongs to the caller. *pages_read grows with each page that is read.
bool run_get(const run_t *run, slice_t key, buffer_t *buffer, entry_t *entry, bool *found,
             uint64_t *pages_read, db_error_t *error);

// The entries of a file in order, with one page of it in memory at a time.
typedef struct {
    const run_t *run;
    buffer_t buffer;
    uint32_t position; // in the index
    uint32_t left, at; // entries of the page after this one, and where they are in the buffer
    bool at_end;
    entry_t entry; // the current one, when at_end is false
    uint64_t *pages_read;
} run_cursor_t;

// Goes to the first entry whose key is not before from.
bool cursor_start(run_cursor_t *cursor, const run_t *run, slice_t from, uint64_t *pages_read,
                  db_error_t *error);
bool cursor_next(run_cursor_t *cursor, db_error_t *error);
void cursor_close(run_cursor_t *cursor);

// Reads the whole file and checks what is between its pages: the order of the keys, the index, the filter,
// the counts, and that each page belongs to something.
bool run_check(const run_t *run, db_error_t *error);

// Writes a file. The entries have to come in the order of their keys.
typedef struct {
    disk_file_t file;
    uint32_t number, page_size, bits_per_key;
    uint8_t *page;
    uint32_t page_number, used, count; // the page being filled
    uint64_t entries, tombstones, bytes;
    buffer_t index, hashes, last_key;
} run_writer_t;

bool writer_start(run_writer_t *writer, disk_t *disk, uint32_t number, uint32_t page_size,
                  uint32_t bits_per_key, db_error_t *error);
bool writer_add(run_writer_t *writer, const entry_t *entry, db_error_t *error);

// Writes the index, the filter and the footer, and syncs the file. The caller syncs the folder.
bool writer_finish(run_writer_t *writer, db_error_t *error);

// Frees what the writer uses, after writer_finish() or in the middle of the file.
void writer_close(run_writer_t *writer);

#endif
