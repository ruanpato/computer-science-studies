// A new folder for the files of a test, and its end.
#ifndef FOLDER_H
#define FOLDER_H

#include "check.h"
#include <dirent.h>
#include <unistd.h>

static char folder[512];

static void make_folder(void) {
    const char *parent = getenv("TMPDIR");
    snprintf(folder, sizeof folder, "%s/dbms_XXXXXX", parent == NULL ? "/tmp" : parent);
    if (mkdtemp(folder) == NULL) {
        perror(folder);
        exit(1);
    }
}

static void empty_folder(void) {
    DIR *directory = opendir(folder);
    char path[1024];
    for (struct dirent *entry; directory != NULL && (entry = readdir(directory)) != NULL;) {
        snprintf(path, sizeof path, "%s/%s", folder, entry->d_name);
        if (entry->d_name[0] != '.')
            unlink(path);
    }
    if (directory != NULL)
        closedir(directory);
}

static void remove_folder(void) {
    empty_folder();
    rmdir(folder);
}

#endif
