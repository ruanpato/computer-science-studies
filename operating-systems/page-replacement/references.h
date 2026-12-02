// The pages a process refers to, one after the other: read from a file of page numbers or from a trace of
// memory accesses, generated from a seed, and written back.
#ifndef REFERENCES_H
#define REFERENCES_H
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#define MAXIMUM_REFERENCES 1000000
#define MAXIMUM_PAGE 999999999

struct reference_string {
    int *pages; // the number of the page of each reference
    int count;
    int *indexes; // the same pages, numbered from 0 to distinct - 1
    int distinct; // how many different pages there are
};

// How the generator draws. The process stays for a while in a locality, a run of neighbouring pages, and then
// moves to another one; now and then it refers to a page outside of it.
struct locality_model {
    uint64_t seed;
    int count;    // references
    int pages;    // of the process, numbered from 0
    int locality; // the pages of a locality, at most `pages`
    int stay;     // the mean number of references before the locality changes
    int strays;   // the percentage of references to any page of the process
};

// Reads page numbers separated by spaces, tabs or line ends. Like the next one, when the file is wrong it
// returns false and the error gives the line and what to change. The name of the file is used only in the
// error.
bool read_pages(FILE *file, const char *file_name, struct reference_string *string, char *error,
                size_t error_size);

// Reads a trace of the cache simulator, "I|R|W address [size]", and divides each address by the size of a
// page. An access that crosses the end of a page refers to both pages.
bool read_trace(FILE *file, const char *file_name, int page_size, struct reference_string *string,
                char *error, size_t error_size);

void generate_references(const struct locality_model *model, struct reference_string *string);
void write_references(FILE *file, const struct reference_string *string);
void free_references(struct reference_string *string);

#endif
