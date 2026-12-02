// A file made of pages of the same size, and the cache that every file shares.
//
// The engine asks for pages and gives pages back; a page moves between the file and the cache only whole.
// Three things are counted for each file:
//
//   requests   times that the engine asked for the content of a page;
//   reads      requests that the cache could not answer, so that the page was read from the file. This is the
//              number that a query reports;
//   writes     pages written to the file, its header included.
//
// Page 0 is the header of the file. It is read when the file opens, stays in memory while the file is open
// and is not counted as a read. It has, after the 16 bytes of every page:
//
//   offset  size  field
//       16     8  the letters DBMSPAGE
//       24     1  version of the format, 1
//       25     1  kind of the file, one of file_kind_t
//       26     2  page size
//       28     4  number of pages, this one included
//       32     4  first page of the list of free pages, or of pages with room in a file of rows; 0 for none
//       36     8  number of items: rows, values or keys
//       44     4  file of rows: page that takes the next row, or 0. Tree: root
//       48     1  file of rows: number of columns
//       49     1  file of rows: the column with an index, from 0, or 255 for none
//       50        file of rows: for each column, 1 byte with its type, 1 with the length of its name, and the
//       name
#ifndef PAGED_FILE_H
#define PAGED_FILE_H

#include "error.h"
#include "page.h"
#include <stdint.h>

typedef enum { FILE_ROWS = 1, FILE_VALUES, FILE_INDEX } file_kind_t;

enum { HEADER_EXTRA = 44, HEADER_COLUMNS = 48 };

#define SMALLEST_CACHE 1
#define LARGEST_CACHE 1024

typedef struct page_cache page_cache_t;

typedef struct {
    uint64_t requests, reads, writes;
} page_counts_t;

typedef struct {
    int descriptor; // -1 when the file is closed
    char *path;
    file_kind_t kind;
    uint32_t page_size;
    uint32_t page_count;
    uint32_t first_free;
    uint64_t items;
    uint8_t *header; // page 0, where the fields from HEADER_EXTRA on are read and written directly
    bool header_changed;
    page_counts_t counts;
    page_cache_t *cache;
} paged_file_t;

// A cache keeps up to that many pages, and gives up the one that was used the longest ago.
page_cache_t *cache_create(int pages);
void cache_destroy(page_cache_t *cache);
int cache_pages(const page_cache_t *cache);

// Forgets every page. The files have to be flushed first. A statement starts with an empty cache, so that
// what it reads does not depend on the statements before it.
void cache_empty(page_cache_t *cache);

// The cache keeps pointers to the paged_file_t, which cannot move while the file is open.
//
// Creates a file with only its header, or opens one that exists. A file that is not of this format, or
// shorter than its header says, is refused. After false, the file is closed.
bool file_create(paged_file_t *file, const char *path, file_kind_t kind, uint32_t page_size,
                 page_cache_t *cache, db_error_t *error);
bool file_open(paged_file_t *file, const char *path, file_kind_t kind, page_cache_t *cache,
               db_error_t *error);

// Writes the pages that changed, and the header after them.
bool file_flush(paged_file_t *file, db_error_t *error);

// Closes the file and forgets its pages. What was not flushed is lost.
void file_close(paged_file_t *file);

#define ALLOW(type) (1u << (type))

// Copies a page to the buffer, of page_size bytes. The type of the page has to be one of those allowed, as in
// ALLOW(PAGE_LEAF) | ALLOW(PAGE_INNER).
bool file_read(paged_file_t *file, uint32_t number, unsigned allowed, uint8_t *page, db_error_t *error);

// Takes the new content of a page. It goes to the file when the cache needs the room, or in file_flush().
bool file_write(paged_file_t *file, uint32_t number, const uint8_t *page, db_error_t *error);

// Adds a page at the end, or takes one from the list of free pages when there is one. The page has no content
// until the next file_write().
bool file_append(paged_file_t *file, uint32_t *number, db_error_t *error);
bool file_allocate(paged_file_t *file, uint32_t *number, db_error_t *error);

// Puts a page in the list of free pages.
bool file_release(paged_file_t *file, uint32_t number, db_error_t *error);

// Says that the file is damaged: "films.index, page 3: ...". Returns false.
bool damaged(const paged_file_t *file, uint32_t number, const char *problem, db_error_t *error);

#endif
