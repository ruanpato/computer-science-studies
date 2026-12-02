#include "paged_file.h"
#include "bytes.h"
#include <errno.h>
#include <fcntl.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

enum {
    AT_MAGIC = 16,
    AT_VERSION = 24,
    AT_KIND = 25,
    AT_PAGE_SIZE = 26,
    AT_PAGE_COUNT = 28,
    AT_FIRST_FREE = 32,
    AT_ITEMS = 36
};

#define MAGIC "DBMSPAGE"
#define MAGIC_SIZE 8
#define VERSION 1

typedef struct {
    paged_file_t *file; // NULL when the frame is empty
    uint32_t number;
    bool changed; // since it was read from the file or written to it
    uint64_t last_use;
    uint8_t *page;
    uint32_t size; // of the block of memory at page
} frame_t;

struct page_cache {
    frame_t *frames;
    int count;
    uint64_t clock;
};

page_cache_t *cache_create(int pages) {
    page_cache_t *cache = malloc(sizeof *cache);
    if (cache == NULL)
        return NULL;
    *cache = (page_cache_t){calloc((size_t)pages, sizeof(frame_t)), pages, 0};
    if (cache->frames == NULL) {
        free(cache);
        return NULL;
    }
    return cache;
}

void cache_destroy(page_cache_t *cache) {
    if (cache == NULL)
        return;
    for (int i = 0; i < cache->count; i++)
        free(cache->frames[i].page);
    free(cache->frames);
    free(cache);
}

int cache_pages(const page_cache_t *cache) {
    return cache->count;
}

void cache_empty(page_cache_t *cache) {
    for (int i = 0; i < cache->count; i++)
        cache->frames[i].file = NULL;
}

// The name of the file without its folder.
static const char *short_name(const paged_file_t *file) {
    const char *slash = strrchr(file->path, '/');
    return slash == NULL ? file->path : slash + 1;
}

bool damaged(const paged_file_t *file, uint32_t number, const char *problem, db_error_t *error) {
    return fail(error, "%s is damaged: page %u: %s", short_name(file), number, problem);
}

static bool read_bytes(const paged_file_t *file, uint8_t *bytes, size_t size, off_t offset,
                       db_error_t *error) {
    size_t done = 0;
    while (done < size) {
        ssize_t count = pread(file->descriptor, bytes + done, size - done, offset + (off_t)done);
        if (count < 0 && errno == EINTR)
            continue;
        if (count < 0)
            return fail(error, "cannot read %s: %s", file->path, strerror(errno));
        if (count == 0)
            return fail(error, "%s is damaged: it ends in the middle of a page", short_name(file));
        done += (size_t)count;
    }
    return true;
}

static bool write_page(paged_file_t *file, uint8_t *page, uint32_t number, db_error_t *error) {
    page_seal(page, file->page_size, number);
    size_t done = 0;
    while (done < file->page_size) {
        ssize_t count = pwrite(file->descriptor, page + done, file->page_size - done,
                               (off_t)number * file->page_size + (off_t)done);
        if (count < 0 && errno == EINTR)
            continue;
        if (count <= 0)
            return fail(error, "cannot write to %s: %s", file->path, strerror(count < 0 ? errno : ENOSPC));
        done += (size_t)count;
    }
    file->counts.writes++;
    return true;
}

static void forget_file(paged_file_t *file) {
    for (int i = 0; i < file->cache->count; i++)
        if (file->cache->frames[i].file == file)
            file->cache->frames[i].file = NULL;
}

void file_close(paged_file_t *file) {
    if (file->descriptor >= 0) {
        forget_file(file);
        close(file->descriptor);
    }
    file->descriptor = -1;
    free(file->path);
    free(file->header);
    file->path = NULL;
    file->header = NULL;
}

static bool start_file(paged_file_t *file, const char *path, file_kind_t kind, int flags, page_cache_t *cache,
                       db_error_t *error) {
    *file = (paged_file_t){.descriptor = -1, .kind = kind, .cache = cache};
    file->path = malloc(strlen(path) + 1);
    file->header = malloc(LARGEST_PAGE);
    if (file->path == NULL || file->header == NULL) {
        file_close(file);
        return fail(error, "there is not enough memory to open %s", path);
    }
    strcpy(file->path, path);
    file->descriptor = open(path, flags, 0666);
    if (file->descriptor < 0) {
        fail(error, "cannot open %s: %s", path, strerror(errno));
        file_close(file);
        return false;
    }
    return true;
}

bool file_create(paged_file_t *file, const char *path, file_kind_t kind, uint32_t page_size,
                 page_cache_t *cache, db_error_t *error) {
    if (!start_file(file, path, kind, O_RDWR | O_CREAT | O_EXCL, cache, error))
        return false;
    file->page_size = page_size;
    file->page_count = 1;
    page_start(file->header, page_size, PAGE_FILE_HEADER, 0);
    memcpy(file->header + AT_MAGIC, MAGIC, MAGIC_SIZE);
    file->header[AT_VERSION] = VERSION;
    file->header[AT_KIND] = (uint8_t)kind;
    put_u16(file->header + AT_PAGE_SIZE, (uint16_t)page_size);
    file->header_changed = true;
    return true;
}

static bool read_header(paged_file_t *file, db_error_t *error) {
    struct stat status;
    if (fstat(file->descriptor, &status) != 0)
        return fail(error, "cannot read %s: %s", file->path, strerror(errno));
    if (status.st_size < SMALLEST_PAGE)
        return fail(error, "%s is damaged: it is too short to have a header", short_name(file));
    if (!read_bytes(file, file->header, SMALLEST_PAGE, 0, error))
        return false;
    if (memcmp(file->header + AT_MAGIC, MAGIC, MAGIC_SIZE) != 0)
        return fail(error, "%s is not a file of this program, or its header is damaged", short_name(file));
    if (file->header[AT_VERSION] != VERSION)
        return fail(error, "%s has version %d of the format, and this program knows version %d",
                    short_name(file), file->header[AT_VERSION], VERSION);
    file->page_size = get_u16(file->header + AT_PAGE_SIZE);
    if (!is_page_size(file->page_size) || status.st_size < (off_t)file->page_size)
        return damaged(file, 0, "it has an impossible page size", error);
    if (!read_bytes(file, file->header, file->page_size, 0, error))
        return false;
    const char *problem = page_problem(file->header, file->page_size, 0);
    if (problem == NULL && page_type(file->header) != PAGE_FILE_HEADER)
        problem = "it is not a header";
    if (problem == NULL && file->header[AT_KIND] != (uint8_t)file->kind)
        problem = "it is the header of another kind of file";
    if (problem != NULL)
        return damaged(file, 0, problem, error);
    file->page_count = get_u32(file->header + AT_PAGE_COUNT);
    file->first_free = get_u32(file->header + AT_FIRST_FREE);
    file->items = get_u64(file->header + AT_ITEMS);
    if (file->page_count == 0 || file->first_free >= file->page_count)
        return damaged(file, 0, "it has an impossible number of pages", error);
    if (status.st_size / (off_t)file->page_size < (off_t)file->page_count)
        return fail(error, "%s is damaged: it should have %u pages of %u bytes, and it has only %lld bytes",
                    short_name(file), file->page_count, file->page_size, (long long)status.st_size);
    return true;
}

bool file_open(paged_file_t *file, const char *path, file_kind_t kind, page_cache_t *cache,
               db_error_t *error) {
    if (!start_file(file, path, kind, O_RDWR, cache, error))
        return false;
    if (!read_header(file, error)) {
        file_close(file);
        return false;
    }
    return true;
}

bool file_flush(paged_file_t *file, db_error_t *error) {
    for (int i = 0; i < file->cache->count; i++) {
        frame_t *frame = &file->cache->frames[i];
        if (frame->file != file || !frame->changed)
            continue;
        if (!write_page(file, frame->page, frame->number, error))
            return false;
        frame->changed = false;
    }
    if (!file->header_changed)
        return true;
    put_u32(file->header + AT_PAGE_COUNT, file->page_count);
    put_u32(file->header + AT_FIRST_FREE, file->first_free);
    put_u64(file->header + AT_ITEMS, file->items);
    if (!write_page(file, file->header, 0, error))
        return false;
    file->header_changed = false;
    return true;
}

static frame_t *find_frame(page_cache_t *cache, const paged_file_t *file, uint32_t number) {
    for (int i = 0; i < cache->count; i++) {
        frame_t *frame = &cache->frames[i];
        if (frame->file == file && frame->number == number) {
            frame->last_use = ++cache->clock;
            return frame;
        }
    }
    return NULL;
}

// Returns an empty frame for a page of the file, after giving up the page used the longest ago when there is
// no empty one. A page that changed is written before it is given up.
static frame_t *make_room(paged_file_t *file, db_error_t *error) {
    page_cache_t *cache = file->cache;
    frame_t *chosen = &cache->frames[0];
    for (int i = 0; i < cache->count && chosen->file != NULL; i++)
        if (cache->frames[i].file == NULL || cache->frames[i].last_use < chosen->last_use)
            chosen = &cache->frames[i];
    if (chosen->file != NULL && chosen->changed &&
        !write_page(chosen->file, chosen->page, chosen->number, error))
        return NULL;
    chosen->file = NULL;
    if (chosen->size < file->page_size) {
        uint8_t *page = realloc(chosen->page, file->page_size);
        if (page == NULL) {
            fail(error, "there is not enough memory for the cache");
            return NULL;
        }
        chosen->page = page;
        chosen->size = file->page_size;
    }
    return chosen;
}

static void fill_frame(frame_t *frame, paged_file_t *file, uint32_t number, bool changed) {
    frame->file = file;
    frame->number = number;
    frame->changed = changed;
    frame->last_use = ++file->cache->clock;
}

bool file_read(paged_file_t *file, uint32_t number, unsigned allowed, uint8_t *page, db_error_t *error) {
    file->counts.requests++;
    if (number == 0 || number >= file->page_count)
        return damaged(file, number, "something points to this page, which does not exist", error);
    frame_t *frame = find_frame(file->cache, file, number);
    if (frame == NULL) {
        frame = make_room(file, error);
        if (frame == NULL ||
            !read_bytes(file, frame->page, file->page_size, (off_t)number * file->page_size, error))
            return false;
        file->counts.reads++;
        const char *problem = page_problem(frame->page, file->page_size, number);
        if (problem != NULL)
            return damaged(file, number, problem, error);
        fill_frame(frame, file, number, false);
    }
    if ((ALLOW(page_type(frame->page)) & allowed) == 0)
        return damaged(file, number, "something points to this page, which is of another type", error);
    memcpy(page, frame->page, file->page_size);
    return true;
}

bool file_write(paged_file_t *file, uint32_t number, const uint8_t *page, db_error_t *error) {
    frame_t *frame = find_frame(file->cache, file, number);
    if (frame == NULL)
        frame = make_room(file, error);
    if (frame == NULL)
        return false;
    memcpy(frame->page, page, file->page_size);
    fill_frame(frame, file, number, true);
    return true;
}

bool file_append(paged_file_t *file, uint32_t *number, db_error_t *error) {
    if (file->page_count == UINT32_MAX)
        return fail(error, "%s has as many pages as a file can have", short_name(file));
    *number = file->page_count++;
    file->header_changed = true;
    return true;
}

bool file_allocate(paged_file_t *file, uint32_t *number, db_error_t *error) {
    if (file->first_free == 0)
        return file_append(file, number, error);
    uint8_t page[LARGEST_PAGE];
    *number = file->first_free;
    if (!file_read(file, *number, ALLOW(PAGE_FREE), page, error))
        return false;
    file->first_free = page_link(page);
    file->header_changed = true;
    return true;
}

bool file_release(paged_file_t *file, uint32_t number, db_error_t *error) {
    uint8_t page[LARGEST_PAGE];
    page_start(page, file->page_size, PAGE_FREE, number);
    page_set_link(page, file->first_free);
    file->first_free = number;
    file->header_changed = true;
    return file_write(file, number, page, error);
}
