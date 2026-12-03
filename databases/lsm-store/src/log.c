#include "log.h"
#include "bytes.h"
#include "page.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { VERSION = 1, SEED = 8 }; // the room before a record, for what is in its checksum and not in the file

static const char magic[] = "LSMWRLOG";

void log_name(uint32_t number, char name[LONGEST_FILE_NAME + 1]) {
    snprintf(name, LONGEST_FILE_NAME + 1, "%06" PRIu32 ".log", number);
}

static bool log_damaged(const write_log_t *log, uint64_t offset, const char *problem, db_error_t *error) {
    return fail(error, "%s/%s is damaged: byte %" PRIu64 ": %s", log->file.disk->folder, log->file.name,
                offset, problem);
}

bool log_create(write_log_t *log, disk_t *disk, uint32_t number, db_error_t *error) {
    char name[LONGEST_FILE_NAME + 1];
    uint8_t header[LOG_HEADER];
    log_name(number, name);
    *log = (write_log_t){.number = number, .closed = true};
    memcpy(header, magic, 8);
    put_u32(header + 8, VERSION);
    put_u32(header + 12, number);
    put_u32(header + 16, crc32_of(header, 16));
    if (disk_create(disk, name, &log->file, error) && disk_append(&log->file, header, sizeof header, error) &&
        disk_sync(&log->file, error))
        return true;
    log_close(log);
    return false;
}

// The checksum of a record that comes after 8 bytes of room. The number and the offset take the place of that
// room and of the field of the checksum while it is computed.
static uint32_t seal_of(uint8_t *room, uint32_t number, uint64_t offset, uint32_t length) {
    uint8_t saved[SEED + 4];
    memcpy(saved, room, sizeof saved);
    put_u32(room, number);
    put_u64(room + 4, offset);
    uint32_t crc = crc32_of(room, sizeof saved + 4 + length);
    memcpy(room, saved, sizeof saved);
    return crc;
}

bool log_write(write_log_t *log, const entry_t *changes, uint32_t count, db_error_t *error) {
    buffer_t buffer = {0};
    uint64_t length = 4;
    for (uint32_t i = 0; i < count; i++)
        length += entry_size(&changes[i]);
    if (length > UINT32_MAX / 2)
        return fail(error, "the changes have %" PRIu64 " bytes, too many for one record", length);
    if (buffer_extend(&buffer, SEED + 8 + (uint32_t)length, error) == NULL)
        return false;
    uint8_t *record = buffer.bytes + SEED, *next = record + LOG_RECORD;
    put_u32(record + 4, (uint32_t)length);
    put_u32(record + 8, count);
    for (uint32_t i = 0; i < count; i++) {
        entry_put(next, &changes[i]);
        next += entry_size(&changes[i]);
    }
    put_u32(record, seal_of(buffer.bytes, log->number, log->file.size, (uint32_t)length));
    bool good = disk_append(&log->file, record, 8 + length, error) && disk_sync(&log->file, error);
    log->closed = count == 0;
    buffer_free(&buffer);
    return good;
}

bool log_finish(write_log_t *log, db_error_t *error) {
    return log->closed || log_write(log, NULL, 0, error);
}

void log_close(write_log_t *log) {
    disk_close_file(&log->file);
}

// Returns the size of the record at an offset of the file, or 0 when there is no right one there. The bytes
// of the file start after the room in the buffer.
static uint32_t record_at(uint8_t *buffer, uint32_t number, uint64_t size, uint64_t offset) {
    const uint8_t *record = buffer + SEED + offset;
    if (size - offset < LOG_RECORD)
        return 0;
    uint32_t length = get_u32(record + 4);
    if (length < 4 || length > size - offset - 8)
        return 0;
    return seal_of(buffer + offset, number, offset, length) == get_u32(record) ? 8 + length : 0;
}

static bool visit_record(const write_log_t *log, uint64_t offset, const uint8_t *record, uint32_t size,
                         change_visitor_t visit, void *context, db_error_t *error) {
    uint32_t count = get_u32(record + 8), at = LOG_RECORD;
    entry_t change;
    for (; count > 0; count--) {
        uint32_t taken = entry_get(record + at, size - at, &change);
        if (taken == 0)
            return log_damaged(log, offset + at, "there is no change where the record says", error);
        if (!visit(&change, context, error))
            return false;
        at += taken;
    }
    return at == size || log_damaged(log, offset + at, "the record is longer than its changes", error);
}

static bool read_records(write_log_t *log, buffer_t *buffer, change_visitor_t visit, void *context,
                         uint64_t *dropped, db_error_t *error) {
    uint64_t size = log->file.size, offset = LOG_HEADER;
    if (size > UINT32_MAX / 2)
        return log_damaged(log, 0, "the file is too long to be a log", error);
    if (buffer_extend(buffer, SEED + (uint32_t)size, error) == NULL ||
        !disk_read(&log->file, 0, buffer->bytes + SEED, size, error))
        return false;
    const uint8_t *header = buffer->bytes + SEED;
    if (size < LOG_HEADER || memcmp(header, magic, 8) != 0 || get_u32(header + 8) != VERSION ||
        get_u32(header + 12) != log->number || get_u32(header + 16) != crc32_of(header, 16))
        return log_damaged(log, 0, "it does not start as a log with this number does", error);
    while (offset < size) {
        uint32_t record = record_at(buffer->bytes, log->number, size, offset);
        if (record == 0)
            break;
        if (!visit_record(log, offset, header + offset, record, visit, context, error))
            return false;
        log->closed = get_u32(header + offset + 8) == 0;
        offset += record;
    }
    for (uint64_t next = offset + 1; next < size; next++)
        if (record_at(buffer->bytes, log->number, size, next) != 0)
            return log_damaged(log, offset, "the record is wrong, and there are right ones after it", error);
    *dropped = size - offset;
    return true;
}

bool log_open(write_log_t *log, disk_t *disk, uint32_t number, change_visitor_t visit, void *context,
              uint64_t *dropped, db_error_t *error) {
    char name[LONGEST_FILE_NAME + 1];
    buffer_t buffer = {0};
    log_name(number, name);
    *log = (write_log_t){.number = number, .closed = true};
    bool good = disk_open_file(disk, name, &log->file, NULL, error) &&
                read_records(log, &buffer, visit, context, dropped, error);
    buffer_free(&buffer);
    // The next record has to come right after the last one, and not after something that was never finished.
    if (good && *dropped > 0)
        good = disk_truncate(&log->file, log->file.size - *dropped, error) && disk_sync(&log->file, error);
    if (!good)
        log_close(log);
    return good;
}
