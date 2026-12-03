#include "disk.h"
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#define LOCK_NAME "lock"

static bool step_failed(const disk_t *disk, const char *name, const char *what, db_error_t *error) {
    return fail(error, "%s/%s could not be %s: %s", disk->folder, name, what, strerror(errno));
}

// Tells the watcher about a step. The error of a step that it refuses is the one of a disk that failed.
static bool allowed(const disk_t *disk, step_t step) {
    if (disk->watch == NULL || disk->watch(&step, disk->context))
        return true;
    errno = EIO;
    return false;
}

// Makes the name of the folder itself durable: it is in the folder above.
static bool sync_parent(const char *folder) {
    char *path = strdup(folder);
    if (path == NULL)
        return false;
    for (size_t end = strlen(path); end > 1 && path[end - 1] == '/';)
        path[--end] = '\0';
    char *slash = strrchr(path, '/');
    if (slash != NULL)
        slash[slash == path ? 1 : 0] = '\0';
    int descriptor = open(slash == NULL ? "." : path, O_RDONLY | O_DIRECTORY);
    bool good = descriptor >= 0 && fsync(descriptor) == 0;
    if (descriptor >= 0)
        close(descriptor);
    free(path);
    return good;
}

bool disk_open(disk_t *disk, const char *folder, db_error_t *error) {
    disk->lock_descriptor = disk->folder_descriptor = -1;
    if ((disk->folder = strdup(folder)) == NULL)
        return fail(error, "there is not enough memory to open %s", folder);
    if (mkdir(folder, 0777) == 0) {
        if (!disk->without_sync && !sync_parent(folder)) {
            fail(error, "%s was created, but could not be synced: %s", folder, strerror(errno));
            disk_close(disk);
            return false;
        }
    } else if (errno != EEXIST) {
        fail(error, "%s could not be created: %s", folder, strerror(errno));
        disk_close(disk);
        return false;
    }
    disk->folder_descriptor = open(folder, O_RDONLY | O_DIRECTORY);
    if (disk->folder_descriptor >= 0)
        disk->lock_descriptor = openat(disk->folder_descriptor, LOCK_NAME, O_RDWR | O_CREAT, 0666);
    if (disk->lock_descriptor < 0) {
        fail(error, "%s could not be opened: %s", folder, strerror(errno));
        disk_close(disk);
        return false;
    }
    // The system gives the lock back when the program ends, even when it is killed.
    if (lockf(disk->lock_descriptor, F_TLOCK, 0) != 0 && (errno == EACCES || errno == EAGAIN)) {
        fail(error, "%s is open in another program. Close it there first", folder);
        disk_close(disk);
        return false;
    }
    return true;
}

void disk_close(disk_t *disk) {
    if (disk->lock_descriptor >= 0)
        close(disk->lock_descriptor);
    if (disk->folder_descriptor >= 0)
        close(disk->folder_descriptor);
    disk->lock_descriptor = disk->folder_descriptor = -1;
    free(disk->folder);
    disk->folder = NULL;
}

bool disk_list(disk_t *disk, name_visitor_t visit, void *context, db_error_t *error) {
    DIR *directory = opendir(disk->folder);
    if (directory == NULL)
        return fail(error, "%s could not be listed: %s", disk->folder, strerror(errno));
    bool good = true;
    struct dirent *entry;
    while (good && (errno = 0, entry = readdir(directory)) != NULL)
        if (strcmp(entry->d_name, ".") != 0 && strcmp(entry->d_name, "..") != 0 &&
            strcmp(entry->d_name, LOCK_NAME) != 0)
            good = visit(entry->d_name, context, error);
    if (good && errno != 0)
        good = fail(error, "%s could not be listed: %s", disk->folder, strerror(errno));
    closedir(directory);
    return good;
}

static void name_file(disk_file_t *file, disk_t *disk, const char *name) {
    *file = (disk_file_t){.disk = disk, .descriptor = -1};
    snprintf(file->name, sizeof file->name, "%s", name);
}

bool disk_create(disk_t *disk, const char *name, disk_file_t *file, db_error_t *error) {
    name_file(file, disk, name);
    if (allowed(disk, (step_t){.kind = STEP_CREATE, .name = name}))
        file->descriptor = openat(disk->folder_descriptor, name, O_RDWR | O_CREAT | O_EXCL, 0666);
    return file->descriptor >= 0 || step_failed(disk, name, "created", error);
}

bool disk_open_file(disk_t *disk, const char *name, disk_file_t *file, bool *missing, db_error_t *error) {
    struct stat status;
    name_file(file, disk, name);
    file->descriptor = openat(disk->folder_descriptor, name, O_RDWR);
    if (missing != NULL)
        *missing = file->descriptor < 0 && errno == ENOENT;
    if (file->descriptor < 0 || fstat(file->descriptor, &status) != 0) {
        step_failed(disk, name, "opened", error);
        disk_close_file(file);
        return false;
    }
    file->size = (uint64_t)status.st_size;
    return true;
}

void disk_close_file(disk_file_t *file) {
    if (file->descriptor >= 0)
        close(file->descriptor);
    file->descriptor = -1;
}

bool disk_append(disk_file_t *file, const uint8_t *bytes, size_t length, db_error_t *error) {
    if (!allowed(file->disk, (step_t){STEP_APPEND, file->name, NULL, file->size, bytes, length}))
        return step_failed(file->disk, file->name, "written", error);
    while (length > 0) {
        ssize_t written = pwrite(file->descriptor, bytes, length, (off_t)file->size);
        if (written < 0 && errno == EINTR)
            continue;
        if (written <= 0)
            return step_failed(file->disk, file->name, "written", error);
        bytes += written;
        length -= (size_t)written;
        file->size += (uint64_t)written;
    }
    return true;
}

bool disk_read(const disk_file_t *file, uint64_t offset, uint8_t *bytes, size_t length, db_error_t *error) {
    while (length > 0) {
        ssize_t got = pread(file->descriptor, bytes, length, (off_t)offset);
        if (got < 0 && errno == EINTR)
            continue;
        if (got < 0)
            return step_failed(file->disk, file->name, "read", error);
        if (got == 0)
            return fail(error, "%s/%s is damaged: it ends at byte %llu", file->disk->folder, file->name,
                        (unsigned long long)offset);
        bytes += got;
        length -= (size_t)got;
        offset += (uint64_t)got;
    }
    return true;
}

bool disk_truncate(disk_file_t *file, uint64_t size, db_error_t *error) {
    if (!allowed(file->disk, (step_t){.kind = STEP_TRUNCATE, .name = file->name, .offset = size}) ||
        ftruncate(file->descriptor, (off_t)size) != 0)
        return step_failed(file->disk, file->name, "cut", error);
    file->size = size;
    return true;
}

bool disk_sync(disk_file_t *file, db_error_t *error) {
    return (allowed(file->disk, (step_t){.kind = STEP_SYNC, .name = file->name}) &&
            (file->disk->without_sync || fsync(file->descriptor) == 0)) ||
           step_failed(file->disk, file->name, "synced", error);
}

bool disk_rename(disk_t *disk, const char *name, const char *new_name, db_error_t *error) {
    return (allowed(disk, (step_t){.kind = STEP_RENAME, .name = name, .new_name = new_name}) &&
            renameat(disk->folder_descriptor, name, disk->folder_descriptor, new_name) == 0) ||
           step_failed(disk, name, "renamed", error);
}

bool disk_remove(disk_t *disk, const char *name, db_error_t *error) {
    return (allowed(disk, (step_t){.kind = STEP_REMOVE, .name = name}) &&
            unlinkat(disk->folder_descriptor, name, 0) == 0) ||
           step_failed(disk, name, "removed", error);
}

bool disk_sync_folder(disk_t *disk, db_error_t *error) {
    return (allowed(disk, (step_t){.kind = STEP_SYNC_FOLDER, .name = disk->folder}) &&
            (disk->without_sync || fsync(disk->folder_descriptor) == 0)) ||
           step_failed(disk, "", "synced", error);
}
