#include "manifest.h"
#include "entry.h"
#include "page.h"
#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { LONGEST_LINE = 80 };

static const char *const policies[] = {"leveling", "tiering"};

const char *policy_name(policy_t policy) {
    return policies[policy];
}

bool policy_from_name(const char *name, policy_t *policy) {
    for (int i = 0; i < 2; i++)
        if (strcmp(name, policies[i]) == 0) {
            *policy = (policy_t)i;
            return true;
        }
    return false;
}

bool settings_check(const settings_t *settings, db_error_t *error) {
    if (!is_page_size(settings->page_size))
        return fail(error, "a page has a power of two of bytes, from %d to %d", SMALLEST_PAGE, LARGEST_PAGE);
    if (settings->memtable_bytes < 1 || settings->memtable_bytes > 1u << 30)
        return fail(error, "the memtable has from 1 to %u bytes", 1u << 30);
    if (settings->fan_out < 2 || settings->fan_out > 64)
        return fail(error, "the fan-out goes from 2 to 64");
    return settings->bits_per_key <= 64 || fail(error, "the filters have from 0 to 64 bits for each key");
}

__attribute__((format(printf, 3, 4))) static bool add_line(buffer_t *text, db_error_t *error,
                                                           const char *format, ...) {
    char line[LONGEST_LINE];
    va_list arguments;
    va_start(arguments, format);
    int length = vsnprintf(line, sizeof line, format, arguments);
    va_end(arguments);
    uint8_t *bytes = buffer_extend(text, (uint32_t)length, error);
    if (bytes != NULL)
        memcpy(bytes, line, (size_t)length);
    return bytes != NULL;
}

static bool write_text(const manifest_t *manifest, buffer_t *text, db_error_t *error) {
    const settings_t *settings = &manifest->settings;
    bool good = add_line(text, error, "lsm-store 1\npage-size %" PRIu32 "\nmemtable %" PRIu32 "\n",
                         settings->page_size, settings->memtable_bytes) &&
                add_line(text, error, "policy %s\nfan-out %" PRIu32 "\nbits-per-key %" PRIu32 "\n",
                         policy_name(settings->policy), settings->fan_out, settings->bits_per_key) &&
                add_line(text, error, "next %" PRIu32 "\nlog %" PRIu32 "\n", manifest->next, manifest->log);
    for (uint32_t i = 0; i < manifest->run_count && good; i++)
        good = add_line(text, error, "run %" PRIu32 " level %" PRIu32 " pages %" PRIu32 "\n",
                        manifest->runs[i].number, manifest->runs[i].level, manifest->runs[i].pages);
    return good && add_line(text, error, "checksum %08" PRIx32 "\n", crc32_of(text->bytes, text->length));
}

bool manifest_write(disk_t *disk, const manifest_t *manifest, uint64_t *bytes, db_error_t *error) {
    buffer_t text = {0};
    disk_file_t file = {.descriptor = -1};
    bool good = write_text(manifest, &text, error) && disk_create(disk, NEW_MANIFEST_NAME, &file, error) &&
                disk_append(&file, text.bytes, text.length, error) && disk_sync(&file, error);
    disk_close_file(&file);
    good =
        good && disk_rename(disk, NEW_MANIFEST_NAME, MANIFEST_NAME, error) && disk_sync_folder(disk, error);
    *bytes += text.length;
    buffer_free(&text);
    return good;
}

static bool read_runs(const char *text, manifest_t *manifest, db_error_t *error) {
    for (const char *line = strstr(text, "\nrun "); line != NULL; line = strstr(line + 1, "\nrun ")) {
        manifest_run_t run;
        if (sscanf(line, "\nrun %" SCNu32 " level %" SCNu32 " pages %" SCNu32, &run.number, &run.level,
                   &run.pages) != 3)
            return true; // the comparison of the texts will notice
        manifest_run_t *runs = realloc(manifest->runs, (manifest->run_count + 1) * sizeof *runs);
        if (runs == NULL)
            return fail(error, "there is not enough memory for the manifest");
        manifest->runs = runs;
        runs[manifest->run_count++] = run;
    }
    return true;
}

// Takes what it can from the text, writes the manifest that this would be, and compares them: they are equal
// only when the text is right, and then nothing in it was ignored.
static bool parse(const buffer_t *text, manifest_t *manifest, bool *right, db_error_t *error) {
    char policy[16] = "";
    buffer_t again = {0};
    settings_t *settings = &manifest->settings;
    *right = sscanf((const char *)text->bytes,
                    "lsm-store 1 page-size %" SCNu32 " memtable %" SCNu32 " policy %15s fan-out %" SCNu32
                    " bits-per-key %" SCNu32 " next %" SCNu32 " log %" SCNu32,
                    &settings->page_size, &settings->memtable_bytes, policy, &settings->fan_out,
                    &settings->bits_per_key, &manifest->next, &manifest->log) == 7 &&
             policy_from_name(policy, &settings->policy);
    if (!*right)
        return true;
    bool good = read_runs((const char *)text->bytes, manifest, error) && write_text(manifest, &again, error);
    *right = good && again.length == text->length - 1 && memcmp(again.bytes, text->bytes, again.length) == 0;
    buffer_free(&again);
    return good;
}

// The numbers are different from each other and below the next one, and the levels do not go back.
static bool makes_sense(const manifest_t *manifest) {
    db_error_t ignored;
    if (!settings_check(&manifest->settings, &ignored) || manifest->log >= manifest->next)
        return false;
    for (uint32_t i = 0; i < manifest->run_count; i++) {
        const manifest_run_t *run = &manifest->runs[i];
        if (run->number >= manifest->next || run->number == manifest->log || run->level < 1 ||
            (i > 0 && run->level < run[-1].level))
            return false;
        for (uint32_t j = 0; j < i; j++)
            if (manifest->runs[j].number == run->number)
                return false;
    }
    return true;
}

bool manifest_read(disk_t *disk, manifest_t *manifest, bool *exists, db_error_t *error) {
    disk_file_t file;
    buffer_t text = {0};
    bool missing, right = false;
    *manifest = (manifest_t){0};
    bool good = disk_open_file(disk, MANIFEST_NAME, &file, &missing, error);
    *exists = !missing;
    if (missing)
        return true;
    if (good && file.size <= 1u << 24) {
        good = buffer_extend(&text, (uint32_t)file.size + 1, error) != NULL &&
               disk_read(&file, 0, text.bytes, file.size, error);
        if (good)
            text.bytes[file.size] = '\0';
        good = good && parse(&text, manifest, &right, error);
    }
    disk_close_file(&file);
    buffer_free(&text);
    if (good && !(right && makes_sense(manifest)))
        good = fail(error, "%s/%s is damaged: it is not what the program wrote", disk->folder, MANIFEST_NAME);
    if (!good)
        manifest_free(manifest);
    return good;
}

void manifest_free(manifest_t *manifest) {
    free(manifest->runs);
    manifest->runs = NULL;
    manifest->run_count = 0;
}
