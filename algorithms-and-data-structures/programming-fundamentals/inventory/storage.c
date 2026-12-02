#include "storage.h"
#include <ctype.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

bool parse_number(const char *text, long minimum, long maximum, long *number) {
    char *end;
    if (!isdigit((unsigned char)text[0]) && text[0] != '-')
        return false;
    errno = 0;
    long value = strtol(text, &end, 10);
    if (errno != 0 || end == text || *end != '\0' || value < minimum || value > maximum)
        return false;
    *number = value;
    return true;
}

bool parse_price(const char *text, long *cents) {
    long value = 0;
    int digits = 0, decimals = 0;
    bool point = false;
    for (; *text != '\0'; text++) {
        if (*text == '.' && !point && digits > 0) {
            point = true;
            continue;
        }
        if (!isdigit((unsigned char)*text) || (point && decimals == 2) || value > MAXIMUM_PRICE)
            return false;
        value = value * 10 + (*text - '0');
        digits++;
        decimals += point;
    }
    if (digits == 0 || (point && decimals == 0))
        return false;
    for (; decimals < 2; decimals++)
        value *= 10;
    if (value > MAXIMUM_PRICE)
        return false;
    *cents = value;
    return true;
}

bool parse_place(const char *text, struct place *place) {
    long slot;
    int shelf = toupper((unsigned char)text[0]);
    if (shelf < 'A' || shelf > 'Z' || !parse_number(text + 1, 1, MAXIMUM_SLOT, &slot))
        return false;
    place->shelf = (char)shelf;
    place->slot = (int)slot;
    return true;
}

// Copies the text up to the next ';' into field and returns what comes after the ';', or NULL.
static const char *next_field(const char *text, char *field, size_t size) {
    const char *end = strchr(text, ';');
    if (end == NULL || (size_t)(end - text) >= size)
        return NULL;
    memcpy(field, text, (size_t)(end - text));
    field[end - text] = '\0';
    return end + 1;
}

bool parse_item(const char *line, struct item *item) {
    char fields[5][20];
    long code, quantity, minimum;
    struct item read;
    for (int i = 0; i < 5; i++) {
        line = next_field(line, fields[i], sizeof fields[i]);
        if (line == NULL)
            return false;
    }
    if (strlen(line) >= sizeof read.name || !parse_number(fields[0], 1, MAXIMUM_CODE, &code) ||
        !parse_number(fields[1], 0, MAXIMUM_QUANTITY, &quantity) ||
        !parse_number(fields[2], 0, MAXIMUM_QUANTITY, &minimum) || !parse_price(fields[3], &read.price) ||
        !parse_place(fields[4], &read.place))
        return false;
    strcpy(read.name, line);
    read.code = (int)code;
    read.quantity = (int)quantity;
    read.minimum = (int)minimum;
    if (!is_valid_item(&read))
        return false;
    *item = read;
    return true;
}

enum file_result load_inventory(const char *path, struct inventory *inventory, int *line) {
    char text[LINE_SIZE];
    struct inventory read;
    struct item item;
    FILE *file = fopen(path, "r");
    if (file == NULL)
        return errno == ENOENT ? FILE_MISSING : FILE_UNREADABLE;
    clear_inventory(&read);
    for (*line = 1; fgets(text, sizeof text, file) != NULL; (*line)++) {
        bool whole = strchr(text, '\n') != NULL || feof(file);
        text[strcspn(text, "\r\n")] = '\0';
        if (whole && (text[0] == '\0' || text[0] == '#'))
            continue;
        if (!whole || !parse_item(text, &item) || add_item(&read, item) != DONE) {
            fclose(file);
            return FILE_INVALID;
        }
    }
    bool failed = ferror(file) != 0;
    fclose(file);
    if (failed)
        return FILE_UNREADABLE;
    *inventory = read;
    return FILE_READY;
}

bool save_inventory(const char *path, const struct inventory *inventory) {
    char temporary[FILENAME_MAX];
    int length = snprintf(temporary, sizeof temporary, "%s.new", path);
    if (length < 0 || (size_t)length >= sizeof temporary)
        return false;
    FILE *file = fopen(temporary, "w");
    if (file == NULL)
        return false;
    fprintf(file, "# code;quantity;minimum;price;place;name\n");
    for (int i = 0; i < inventory->count; i++) {
        const struct item *item = &inventory->items[i];
        fprintf(file, "%d;%d;%d;%ld.%02ld;%c%d;%s\n", item->code, item->quantity, item->minimum,
                item->price / 100, item->price % 100, item->place.shelf, item->place.slot, item->name);
    }
    bool written = ferror(file) == 0;
    written = fclose(file) == 0 && written;
    if (!written || rename(temporary, path) != 0) {
        remove(temporary);
        return false;
    }
    return true;
}
