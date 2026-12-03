// The write-ahead log: every change goes to the end of this file, and the disk says that it has it, before
// the change is made in the memtable and before the caller gets an answer. After a crash, reading the log
// from its beginning makes the same memtable again.
//
//   offset  size  field of the file
//        0     8  the letters LSMWRLOG
//        8     4  version of the format, 1
//       12     4  number of the log, the one in its name
//       16     4  CRC-32 of the bytes from 0 to 15
//       20        the records
//
//   offset  size  field of a record
//        0     4  CRC-32 of the number of the log (4 bytes), the offset of the record in the file (8 bytes),
//                 the length and the changes
//        4     4  length of the changes, with their count
//        8     4  number of changes; 0 in the record that closes the log
//       12        the changes, as entries
//
// The changes of one record were asked for together, and they are all made or none is. The number and the
// offset are in the checksum so that a piece of another log, or of a value that looks like a log, is not
// taken for a record.
//
// A crash can leave a part of the last record, or something else in its place, and only there: the one before
// it was synced before it was written. So a wrong record at the end is dropped, and one that has a right
// record after it means that the file is damaged. The record that closes the log, written when the store is
// closed, makes the last change not be the last record.
#ifndef LOG_H
#define LOG_H

#include "disk.h"
#include "entry.h"

#define LOG_HEADER 20
#define LOG_RECORD 12 // the fields before the changes

typedef struct {
    disk_file_t file;
    uint32_t number;
    bool closed; // the last record is the one that closes it
} write_log_t;

void log_name(uint32_t number, char name[LONGEST_FILE_NAME + 1]);

// Creates an empty log, and syncs it. The caller syncs the folder.
bool log_create(write_log_t *log, disk_t *disk, uint32_t number, db_error_t *error);

// Opens a log and calls visit with each change, in order. *dropped gets the number of bytes after the last
// right record, which are cut from the file.
typedef bool (*change_visitor_t)(const entry_t *change, void *context, db_error_t *error);
bool log_open(write_log_t *log, disk_t *disk, uint32_t number, change_visitor_t visit, void *context,
              uint64_t *dropped, db_error_t *error);

// Writes a record with the changes and syncs it. After true, they survive a crash. After false, they may or
// may not be there when the store opens again.
bool log_write(write_log_t *log, const entry_t *changes, uint32_t count, db_error_t *error);

// Writes the record that closes the log, when there is something to close.
bool log_finish(write_log_t *log, db_error_t *error);

void log_close(write_log_t *log);

#endif
