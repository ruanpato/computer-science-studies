// The folder of a store, and the few things that the store does to the files in it. Everything that changes
// the folder goes through here, one step at a time, so that a test can see the steps in their order, make one
// of them fail, or ask what would be left if the machine stopped between two of them.
//
// What a step promises after a power cut:
//
//   disk_append, disk_truncate   nothing, until disk_sync() of that file returns
//   disk_create, disk_rename,    nothing, until disk_sync_folder() returns: the names are in the folder, and
//   disk_remove                  the folder is a file of its own
//
// Between a step and its sync, all of it, none of it or a part of it may reach the disk, in any order.
#ifndef DISK_H
#define DISK_H

#include "error.h"
#include <stddef.h>
#include <stdint.h>

typedef enum {
    STEP_CREATE,
    STEP_APPEND,
    STEP_TRUNCATE,
    STEP_SYNC,
    STEP_RENAME,
    STEP_REMOVE,
    STEP_SYNC_FOLDER
} step_kind_t;

typedef struct {
    step_kind_t kind;
    const char *name;     // of the file, or of the folder in STEP_SYNC_FOLDER
    const char *new_name; // in STEP_RENAME
    uint64_t offset;      // in STEP_APPEND, where the bytes start; in STEP_TRUNCATE, the new size
    const uint8_t *bytes; // in STEP_APPEND
    size_t length;
} step_t;

// Called before each step. When it returns false, the step is not done and fails.
typedef bool (*step_watcher_t)(const step_t *step, void *context);

typedef struct {
    char *folder;
    int folder_descriptor, lock_descriptor;
    bool without_sync; // counts and watches the syncs, but does not wait for the disk: for tests and
                       // measurements
    step_watcher_t watch;
    void *context;
} disk_t;

#define LONGEST_FILE_NAME 31

typedef struct {
    disk_t *disk;
    char name[LONGEST_FILE_NAME + 1];
    int descriptor; // -1 when the file is closed
    uint64_t size;
} disk_file_t;

// Opens a folder, and creates it when it does not exist. One program at a time can have it open.
bool disk_open(disk_t *disk, const char *folder, db_error_t *error);
void disk_close(disk_t *disk);

// Calls visit with the name of each file in the folder, but the one of the lock.
typedef bool (*name_visitor_t)(const char *name, void *context, db_error_t *error);
bool disk_list(disk_t *disk, name_visitor_t visit, void *context, db_error_t *error);

// Creates an empty file to append to, which cannot be there already, or opens one that exists. A file that
// does not exist is an error, with *missing set when missing is not NULL.
bool disk_create(disk_t *disk, const char *name, disk_file_t *file, db_error_t *error);
bool disk_open_file(disk_t *disk, const char *name, disk_file_t *file, bool *missing, db_error_t *error);
void disk_close_file(disk_file_t *file);

bool disk_append(disk_file_t *file, const uint8_t *bytes, size_t length, db_error_t *error);
bool disk_read(const disk_file_t *file, uint64_t offset, uint8_t *bytes, size_t length, db_error_t *error);
bool disk_truncate(disk_file_t *file, uint64_t size, db_error_t *error);
bool disk_sync(disk_file_t *file, db_error_t *error);

bool disk_rename(disk_t *disk, const char *name, const char *new_name, db_error_t *error);
bool disk_remove(disk_t *disk, const char *name, db_error_t *error);
bool disk_sync_folder(disk_t *disk, db_error_t *error);

#endif
