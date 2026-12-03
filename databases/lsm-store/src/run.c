#include "run.h"
#include "bytes.h"
#include "page.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { TYPE_ENTRIES = 7, TYPE_MORE, TYPE_INDEX, TYPE_FILTER, TYPE_FOOTER };
enum { VERSION = 1, INDEX_HEADER = 6 };
enum {
    AT_MAGIC = 16,
    AT_VERSION = 24,
    AT_HASHES = 25,
    AT_PAGE_SIZE = 26,
    AT_ENTRY_PAGES = 28,
    AT_INDEX_PAGES = 32,
    AT_FILTER_PAGES = 36,
    AT_ENTRIES = 40,
    AT_TOMBSTONES = 48,
    AT_BITS = 56,
    AT_BYTES = 64,
    AT_NUMBER = 72,
    AT_LAST_KEY = 76
};

static const char magic[] = "LSMSORTD";

uint32_t longest_key(uint32_t page_size) {
    return page_size / 4;
}

void run_name(uint32_t number, char name[LONGEST_FILE_NAME + 1]) {
    snprintf(name, LONGEST_FILE_NAME + 1, "%06" PRIu32 ".run", number);
}

uint32_t run_pages(const run_t *run) {
    return run->entry_pages + run->index_pages + run->filter_pages + 1;
}

uint64_t run_memory(const run_t *run) {
    uint64_t memory = (run->filter.bits + 7) / 8;
    for (uint32_t i = 0; i < run->index_count; i++)
        memory += INDEX_HEADER + run->index[i].key.length;
    return memory;
}

static bool run_damaged(const run_t *run, uint32_t page, const char *problem, db_error_t *error) {
    return fail(error, "%s/%s is damaged: page %" PRIu32 ": %s", run->file.disk->folder, run->file.name, page,
                problem);
}

// Reads a page, and checks what every page has.
static bool read_page(const run_t *run, uint32_t number, int type, uint8_t *page, db_error_t *error) {
    if (!disk_read(&run->file, (uint64_t)number * run->page_size, page, run->page_size, error))
        return false;
    if (get_u32(page) != crc32_of(page + 4, run->page_size - 4))
        return run_damaged(run, number, "its checksum is wrong", error);
    if (get_u32(page + 4) != number)
        return run_damaged(run, number, "it has the number of another page", error);
    return (int)page_type(page) == type || run_damaged(run, number, "it has the wrong type", error);
}

// Opening

static bool read_footer(run_t *run, uint32_t pages, uint8_t *page, db_error_t *error) {
    uint32_t number = pages - 1, size = run->page_size;
    if (!read_page(run, number, TYPE_FOOTER, page, error))
        return false;
    if (memcmp(page + AT_MAGIC, magic, 8) != 0 || page[AT_VERSION] != VERSION ||
        get_u16(page + AT_PAGE_SIZE) != size)
        return run_damaged(run, number, "it is not the footer of a sorted file with this page size", error);
    if (get_u32(page + AT_NUMBER) != run->number)
        return run_damaged(run, number, "it has the number of another file", error);
    run->entry_pages = get_u32(page + AT_ENTRY_PAGES);
    run->index_pages = get_u32(page + AT_INDEX_PAGES);
    run->filter_pages = get_u32(page + AT_FILTER_PAGES);
    run->entries = get_u64(page + AT_ENTRIES);
    run->tombstones = get_u64(page + AT_TOMBSTONES);
    run->filter.bits = get_u64(page + AT_BITS);
    run->bytes = get_u64(page + AT_BYTES);
    run->filter.hashes = page[AT_HASHES];
    uint32_t key = get_u16(page + AT_LAST_KEY), room = size - PAGE_HEADER;
    if ((uint64_t)run->entry_pages + run->index_pages + run->filter_pages + 1 != pages ||
        run->entry_pages == 0 || run->index_pages == 0 || run->entries == 0 ||
        run->tombstones > run->entries || key == 0 || key > longest_key(size))
        return run_damaged(run, number, "its counts are impossible", error);
    if (run->filter.bits > UINT64_C(1) << 32 || run->filter.hashes > MOST_HASHES ||
        (run->filter.bits == 0) != (run->filter.hashes == 0) ||
        ((run->filter.bits + 7) / 8 + room - 1) / room != run->filter_pages)
        return run_damaged(run, number, "its filter is impossible", error);
    uint8_t *last = buffer_extend(&run->last, key, error);
    if (last == NULL)
        return false;
    memcpy(last, page + AT_LAST_KEY + 2, key);
    run->last_key = (slice_t){last, key};
    return true;
}

// Takes the entries of a page of the index, whose bytes stay where they are.
static bool take_index(run_t *run, uint32_t number, const uint8_t *page, db_error_t *error) {
    uint32_t at = PAGE_HEADER, count = page_count(page);
    for (; count > 0; count--, run->index_count++) {
        if (at + INDEX_HEADER > run->page_size || run->index_count == run->entry_pages)
            return run_damaged(run, number, "it has more keys than it can", error);
        index_entry_t *entry = &run->index[run->index_count];
        entry->page = get_u32(page + at);
        entry->key = (slice_t){page + at + INDEX_HEADER, get_u16(page + at + 4)};
        at += INDEX_HEADER + entry->key.length;
        if (entry->key.length == 0 || at > run->page_size)
            return run_damaged(run, number, "a key is longer than its page", error);
        if (run->index_count == 0 ? entry->page != 0
                                  : entry->page <= entry[-1].page || entry->page >= run->entry_pages ||
                                        compare_keys(entry[-1].key, entry->key) >= 0)
            return run_damaged(run, number, "its keys or their pages are not in order", error);
        if (compare_keys(entry->key, run->last_key) > 0)
            return run_damaged(run, number, "a key comes after the last one of the file", error);
    }
    return true;
}

static bool read_index(run_t *run, db_error_t *error) {
    run->index = malloc((size_t)run->entry_pages * sizeof *run->index);
    run->keys = malloc((size_t)run->index_pages * run->page_size);
    if (run->index == NULL || run->keys == NULL)
        return fail(error, "there is not enough memory for the index of %s", run->file.name);
    for (uint32_t i = 0; i < run->index_pages; i++) {
        uint32_t number = run->entry_pages + i;
        uint8_t *page = run->keys + (size_t)i * run->page_size;
        if (!read_page(run, number, TYPE_INDEX, page, error) || !take_index(run, number, page, error))
            return false;
    }
    return run->index_count > 0 || run_damaged(run, run->entry_pages, "the index is empty", error);
}

static bool read_filter(run_t *run, uint8_t *page, db_error_t *error) {
    uint64_t bytes = (run->filter.bits + 7) / 8;
    if (bytes > 0 && (run->filter.array = malloc(bytes)) == NULL)
        return fail(error, "there is not enough memory for the filter of %s", run->file.name);
    uint8_t *next = run->filter.array;
    for (uint32_t i = 0; i < run->filter_pages; i++) {
        uint32_t number = run->entry_pages + run->index_pages + i;
        uint32_t count =
            bytes < run->page_size - PAGE_HEADER ? (uint32_t)bytes : run->page_size - PAGE_HEADER;
        if (!read_page(run, number, TYPE_FILTER, page, error))
            return false;
        if (page_count(page) != count)
            return run_damaged(run, number, "it has the wrong number of bytes of the filter", error);
        memcpy(next, page + PAGE_HEADER, count);
        next += count;
        bytes -= count;
    }
    return true;
}

run_t *run_open(disk_t *disk, uint32_t number, uint32_t page_size, uint32_t pages, db_error_t *error) {
    char name[LONGEST_FILE_NAME + 1];
    run_t *run = calloc(1, sizeof *run);
    uint8_t *page = malloc(page_size);
    run_name(number, name);
    if (run != NULL) {
        run->file.descriptor = -1;
        run->number = number;
        run->page_size = page_size;
    }
    bool good = run != NULL && page != NULL;
    if (!good)
        fail(error, "there is not enough memory to open %s", name);
    good = good && disk_open_file(disk, name, &run->file, NULL, error);
    if (good && (pages == 0 || run->file.size != (uint64_t)pages * page_size))
        good = fail(error, "%s/%s is damaged: it has %" PRIu64 " bytes instead of %" PRIu64, disk->folder,
                    name, run->file.size, (uint64_t)pages * page_size);
    good = good && read_footer(run, pages, page, error) && read_index(run, error) &&
           read_filter(run, page, error);
    free(page);
    if (good)
        return run;
    run_close(run);
    return NULL;
}

void run_close(run_t *run) {
    if (run == NULL)
        return;
    disk_close_file(&run->file);
    buffer_free(&run->last);
    free(run->keys);
    free(run->index);
    free(run->filter.array);
    free(run);
}

// Looking for a key

guess_t run_guess(const run_t *run, slice_t key) {
    if (compare_keys(key, run->index[0].key) < 0 || compare_keys(key, run->last_key) > 0)
        return KEY_OUTSIDE;
    return bloom_may_have(&run->filter, bloom_hash(key)) ? KEY_POSSIBLE : KEY_REFUSED;
}

// The last position of the index whose key is not after key, or 0.
static uint32_t find_position(const run_t *run, slice_t key) {
    uint32_t low = 0, high = run->index_count; // the position is from low to high - 1
    while (high - low > 1) {
        uint32_t middle = low + (high - low) / 2;
        if (compare_keys(run->index[middle].key, key) <= 0)
            low = middle;
        else
            high = middle;
    }
    return low;
}

// Reads the page of a position of the index into the buffer, and checks its entries. When the only one is
// longer than the page, *more is the page where it continues, and only its key was checked.
static bool load_page(const run_t *run, uint32_t position, buffer_t *buffer, uint32_t *more,
                      uint64_t *pages_read, db_error_t *error) {
    uint32_t number = run->index[position].page, size = run->page_size;
    slice_t expected = run->index[position].key;
    buffer->length = 0;
    if (buffer_extend(buffer, size, error) == NULL)
        return false;
    ++*pages_read;
    if (!read_page(run, number, TYPE_ENTRIES, buffer->bytes, error))
        return false;
    uint32_t count = page_count(buffer->bytes), at = PAGE_HEADER;
    *more = page_link(buffer->bytes);
    const uint8_t *first = buffer->bytes + PAGE_HEADER;
    if (count == 0 || get_u16(first) != expected.length ||
        expected.length > size - PAGE_HEADER - ENTRY_HEADER ||
        memcmp(first + ENTRY_HEADER, expected.bytes, expected.length) != 0)
        return run_damaged(run, number, "its first key is not the one of the index", error);
    if (*more != 0)
        return (count == 1 && *more == number + 1) ||
               run_damaged(run, number, "its long entry continues in the wrong place", error);
    entry_t entry, before = {0};
    for (uint32_t i = 0; i < count; i++, before = entry) {
        uint32_t taken = entry_get(buffer->bytes + at, size - at, &entry);
        if (taken == 0)
            return run_damaged(run, number, "an entry does not fit in it", error);
        if (i > 0 && compare_keys(before.key, entry.key) >= 0)
            return run_damaged(run, number, "its keys are not in order", error);
        at += taken;
    }
    return true;
}

// Reads the other pages of a long entry, and puts their bytes after the ones that the buffer has.
static bool load_rest(const run_t *run, buffer_t *buffer, uint32_t number, uint64_t *pages_read,
                      db_error_t *error) {
    uint32_t first = number - 1;
    while (number != 0) {
        uint8_t *page = buffer_extend(buffer, run->page_size, error);
        if (page == NULL)
            return false;
        if (number >= run->entry_pages)
            return run_damaged(run, first, "its long entry continues in the wrong place", error);
        ++*pages_read;
        if (!read_page(run, number, TYPE_MORE, page, error))
            return false;
        uint32_t count = page_count(page), link = page_link(page);
        if (count == 0 || count > run->page_size - PAGE_HEADER || (link != 0 && link != number + 1))
            return run_damaged(run, number, "its part of a long entry is impossible", error);
        memmove(page, page + PAGE_HEADER, count);
        buffer->length -= run->page_size - count;
        number = link;
    }
    entry_t entry;
    return entry_get(buffer->bytes + PAGE_HEADER, buffer->length - PAGE_HEADER, &entry) ==
               buffer->length - PAGE_HEADER ||
           run_damaged(run, first, "its long entry has another length", error);
}

bool run_get(const run_t *run, slice_t key, buffer_t *buffer, entry_t *entry, bool *found,
             uint64_t *pages_read, db_error_t *error) {
    uint32_t position = find_position(run, key), more;
    *found = false;
    if (!load_page(run, position, buffer, &more, pages_read, error))
        return false;
    if (more != 0) {
        if (compare_keys(run->index[position].key, key) != 0)
            return true;
        if (!load_rest(run, buffer, more, pages_read, error))
            return false;
    }
    uint32_t count = page_count(buffer->bytes), at = PAGE_HEADER;
    for (uint32_t i = 0; i < count && !*found; i++) {
        at += entry_get(buffer->bytes + at, buffer->length - at, entry);
        *found = compare_keys(entry->key, key) == 0;
    }
    return true;
}

// Going through the entries

// Reads the next page whose first entry, when it is a long one, is not before from.
static bool cursor_load(run_cursor_t *cursor, slice_t from, db_error_t *error) {
    const run_t *run = cursor->run;
    uint32_t more = 0;
    for (; cursor->position < run->index_count; cursor->position++) {
        if (!load_page(run, cursor->position, &cursor->buffer, &more, cursor->pages_read, error))
            return false;
        if (more == 0 || compare_keys(run->index[cursor->position].key, from) >= 0)
            break;
    }
    cursor->at_end = cursor->position == run->index_count;
    if (cursor->at_end)
        return true;
    if (more != 0 && !load_rest(run, &cursor->buffer, more, cursor->pages_read, error))
        return false;
    cursor->left = page_count(cursor->buffer.bytes);
    cursor->at = PAGE_HEADER;
    return true;
}

bool cursor_next(run_cursor_t *cursor, db_error_t *error) {
    if (cursor->at_end)
        return true;
    if (cursor->left == 0) {
        cursor->position++;
        if (!cursor_load(cursor, (slice_t){0}, error) || cursor->at_end)
            return cursor->at_end;
    }
    cursor->at +=
        entry_get(cursor->buffer.bytes + cursor->at, cursor->buffer.length - cursor->at, &cursor->entry);
    cursor->left--;
    return true;
}

bool cursor_start(run_cursor_t *cursor, const run_t *run, slice_t from, uint64_t *pages_read,
                  db_error_t *error) {
    *cursor = (run_cursor_t){.run = run, .pages_read = pages_read};
    cursor->at_end = compare_keys(run->last_key, from) < 0;
    if (cursor->at_end)
        return true;
    cursor->position = find_position(run, from);
    if (!cursor_load(cursor, from, error))
        return false;
    do {
        if (!cursor_next(cursor, error))
            return false;
    } while (!cursor->at_end && compare_keys(cursor->entry.key, from) < 0);
    return true;
}

void cursor_close(run_cursor_t *cursor) {
    buffer_free(&cursor->buffer);
}

// Checking

static bool check_entries(const run_t *run, bloom_t *filter, db_error_t *error) {
    run_cursor_t cursor;
    buffer_t before = {0};
    uint64_t pages = 0, entries = 0, tombstones = 0, bytes = 0;
    bool good = cursor_start(&cursor, run, (slice_t){0}, &pages, error);
    for (; good && !cursor.at_end; good = good && cursor_next(&cursor, error)) {
        slice_t key = cursor.entry.key;
        if (entries > 0 && compare_keys((slice_t){before.bytes, before.length}, key) >= 0)
            good = run_damaged(run, run->index[cursor.position].page, "its keys come before the last page",
                               error);
        bloom_add(filter, bloom_hash(key));
        entries++;
        tombstones += cursor.entry.deleted;
        bytes += entry_size(&cursor.entry);
        before.length = 0;
        uint8_t *copy = buffer_extend(&before, key.length, error);
        if (copy == NULL)
            good = false;
        else
            memcpy(copy, key.bytes, key.length);
    }
    if (good && pages != run->entry_pages)
        good = run_damaged(run, run->entry_pages - 1, "the index does not lead to every page", error);
    if (good && (entries != run->entries || tombstones != run->tombstones || bytes != run->bytes))
        good = run_damaged(run, run_pages(run) - 1, "it counts another number of entries", error);
    if (good && compare_keys((slice_t){before.bytes, before.length}, run->last_key) != 0)
        good = run_damaged(run, run_pages(run) - 1, "its last key is not the last one", error);
    buffer_free(&before);
    cursor_close(&cursor);
    return good;
}

bool run_check(const run_t *run, db_error_t *error) {
    size_t bytes = (size_t)((run->filter.bits + 7) / 8);
    bloom_t filter = {run->filter.bits, run->filter.hashes, calloc(bytes + 1, 1)};
    if (filter.array == NULL)
        return fail(error, "there is not enough memory to check %s", run->file.name);
    bool good = check_entries(run, &filter, error);
    if (good && bytes > 0 && memcmp(filter.array, run->filter.array, bytes) != 0)
        good = run_damaged(run, run->entry_pages + run->index_pages, "the filter is not the one of the keys",
                           error);
    free(filter.array);
    return good;
}

// Writing

bool writer_start(run_writer_t *writer, disk_t *disk, uint32_t number, uint32_t page_size,
                  uint32_t bits_per_key, db_error_t *error) {
    char name[LONGEST_FILE_NAME + 1];
    run_name(number, name);
    *writer = (run_writer_t){.file.descriptor = -1,
                             .number = number,
                             .page_size = page_size,
                             .bits_per_key = bits_per_key,
                             .page = malloc(page_size)};
    if (writer->page == NULL)
        return fail(error, "there is not enough memory to write %s", name);
    return disk_create(disk, name, &writer->file, error);
}

static void begin_page(run_writer_t *writer, int type) {
    page_start(writer->page, writer->page_size, (page_type_t)type, writer->page_number);
    writer->used = PAGE_HEADER;
    writer->count = 0;
}

static bool end_page(run_writer_t *writer, uint32_t count, uint32_t link, db_error_t *error) {
    page_set_count(writer->page, (uint16_t)count);
    page_set_link(writer->page, link);
    page_seal(writer->page, writer->page_size, writer->page_number);
    writer->page_number++;
    return disk_append(&writer->file, writer->page, writer->page_size, error);
}

// Writes bytes in as many pages as they need, the first of them of one type and the others of another. With
// linked, each page points to the next.
static bool write_bytes(run_writer_t *writer, int type, int next_type, const uint8_t *bytes, uint64_t length,
                        bool linked, db_error_t *error) {
    uint32_t room = writer->page_size - PAGE_HEADER;
    for (bool first = true; length > 0; first = false) {
        uint32_t part = length < room ? (uint32_t)length : room;
        begin_page(writer, first ? type : next_type);
        memcpy(writer->page + PAGE_HEADER, bytes, part);
        bytes += part;
        length -= part;
        if (!end_page(writer, linked && first ? 1 : part, linked && length > 0 ? writer->page_number + 1 : 0,
                      error))
            return false;
    }
    return true;
}

static bool write_long_entry(run_writer_t *writer, const entry_t *entry, db_error_t *error) {
    buffer_t buffer = {0};
    uint32_t size = entry_size(entry);
    uint8_t *bytes = buffer_extend(&buffer, size, error);
    if (bytes != NULL)
        entry_put(bytes, entry);
    bool good = bytes != NULL && write_bytes(writer, TYPE_ENTRIES, TYPE_MORE, bytes, size, true, error);
    buffer_free(&buffer);
    return good;
}

// Remembers a key for the index, for the filter and for the next call.
static bool remember_key(run_writer_t *writer, slice_t key, bool first_of_page, db_error_t *error) {
    uint64_t hash = bloom_hash(key);
    uint8_t *bytes;
    if (first_of_page) {
        if ((bytes = buffer_extend(&writer->index, INDEX_HEADER + key.length, error)) == NULL)
            return false;
        put_u32(bytes, writer->page_number);
        put_u16(bytes + 4, (uint16_t)key.length);
        memcpy(bytes + INDEX_HEADER, key.bytes, key.length);
    }
    if (writer->bits_per_key > 0) {
        if ((bytes = buffer_extend(&writer->hashes, sizeof hash, error)) == NULL)
            return false;
        memcpy(bytes, &hash, sizeof hash);
    }
    writer->last_key.length = 0;
    if ((bytes = buffer_extend(&writer->last_key, key.length, error)) == NULL)
        return false;
    memcpy(bytes, key.bytes, key.length);
    return true;
}

bool writer_add(run_writer_t *writer, const entry_t *entry, db_error_t *error) {
    uint32_t size = entry_size(entry);
    bool is_long = size > writer->page_size - PAGE_HEADER;
    if (writer->entries > 0 &&
        compare_keys((slice_t){writer->last_key.bytes, writer->last_key.length}, entry->key) >= 0)
        return fail(error, "%s would get its keys in the wrong order", writer->file.name);
    if (writer->count > 0 && writer->used + size > writer->page_size) {
        if (!end_page(writer, writer->count, 0, error))
            return false;
        writer->count = 0;
    }
    if (!remember_key(writer, entry->key, writer->count == 0, error))
        return false;
    writer->entries++;
    writer->tombstones += entry->deleted;
    writer->bytes += size;
    if (is_long)
        return write_long_entry(writer, entry, error);
    if (writer->count == 0)
        begin_page(writer, TYPE_ENTRIES);
    entry_put(writer->page + writer->used, entry);
    writer->used += size;
    writer->count++;
    return true;
}

static bool write_index(run_writer_t *writer, db_error_t *error) {
    const uint8_t *next = writer->index.bytes, *end = next + writer->index.length;
    while (next < end) {
        begin_page(writer, TYPE_INDEX);
        for (; next < end; writer->count++) {
            uint32_t size = INDEX_HEADER + get_u16(next + 4);
            if (writer->used + size > writer->page_size)
                break;
            memcpy(writer->page + writer->used, next, size);
            writer->used += size;
            next += size;
        }
        if (!end_page(writer, writer->count, 0, error))
            return false;
    }
    return true;
}

static bool write_filter(run_writer_t *writer, bloom_t *filter, db_error_t *error) {
    filter->bits = writer->entries * writer->bits_per_key;
    if (filter->bits > UINT64_C(1) << 32)
        filter->bits = UINT64_C(1) << 32;
    if (filter->bits == 0)
        return true;
    size_t bytes = (size_t)((filter->bits + 7) / 8);
    filter->hashes = bloom_best_hashes((double)filter->bits / (double)writer->entries);
    if ((filter->array = calloc(bytes, 1)) == NULL)
        return fail(error, "there is not enough memory for the filter of %s", writer->file.name);
    for (uint64_t i = 0; i < writer->entries; i++) {
        uint64_t hash;
        memcpy(&hash, writer->hashes.bytes + i * sizeof hash, sizeof hash);
        bloom_add(filter, hash);
    }
    return write_bytes(writer, TYPE_FILTER, TYPE_FILTER, filter->array, bytes, false, error);
}

bool writer_finish(run_writer_t *writer, db_error_t *error) {
    bloom_t filter = {0};
    if (writer->count > 0 && !end_page(writer, writer->count, 0, error))
        return false;
    uint32_t entry_pages = writer->page_number;
    bool good = write_index(writer, error);
    uint32_t index_pages = writer->page_number - entry_pages;
    good = good && write_filter(writer, &filter, error);
    free(filter.array);
    if (!good)
        return false;
    uint32_t filter_pages = writer->page_number - entry_pages - index_pages;
    uint8_t *page = writer->page;
    begin_page(writer, TYPE_FOOTER);
    memcpy(page + AT_MAGIC, magic, 8);
    page[AT_VERSION] = VERSION;
    page[AT_HASHES] = (uint8_t)filter.hashes;
    put_u16(page + AT_PAGE_SIZE, (uint16_t)writer->page_size);
    put_u32(page + AT_ENTRY_PAGES, entry_pages);
    put_u32(page + AT_INDEX_PAGES, index_pages);
    put_u32(page + AT_FILTER_PAGES, filter_pages);
    put_u64(page + AT_ENTRIES, writer->entries);
    put_u64(page + AT_TOMBSTONES, writer->tombstones);
    put_u64(page + AT_BITS, filter.bits);
    put_u64(page + AT_BYTES, writer->bytes);
    put_u32(page + AT_NUMBER, writer->number);
    put_u16(page + AT_LAST_KEY, (uint16_t)writer->last_key.length);
    memcpy(page + AT_LAST_KEY + 2, writer->last_key.bytes, writer->last_key.length);
    return end_page(writer, 0, 0, error) && disk_sync(&writer->file, error);
}

void writer_close(run_writer_t *writer) {
    disk_close_file(&writer->file);
    free(writer->page);
    writer->page = NULL;
    buffer_free(&writer->index);
    buffer_free(&writer->hashes);
    buffer_free(&writer->last_key);
}
