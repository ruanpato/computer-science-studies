// Turns items into lines of text and back, and keeps an inventory in a text file.
#ifndef STORAGE_H
#define STORAGE_H

#include "inventory.h"

#define LINE_SIZE 200 // the longest line that is read, counting the '\n' and the '\0'

enum file_result {
    FILE_READY,
    FILE_MISSING,    // there is no such file yet
    FILE_UNREADABLE, // the file is there and cannot be read
    FILE_INVALID     // a line has no item, or an item that does not fit the ones before it
};

// Reads a whole number from minimum to maximum, and nothing else, from a text.
bool parse_number(const char *text, long minimum, long maximum, long *number);

// Reads an amount such as 12, 12.5 or 12.50 into cents.
bool parse_price(const char *text, long *cents);

// Reads a shelf and a slot, such as B12.
bool parse_place(const char *text, struct place *place);

// Reads a line written as code;quantity;minimum;price;place;name.
bool parse_item(const char *line, struct item *item);

// Replaces the inventory with the items of the file. When the answer is FILE_INVALID, *line is the number of
// the line at fault. Unless the answer is FILE_READY, the inventory stays as it was.
enum file_result load_inventory(const char *path, struct inventory *inventory, int *line);

// Writes a new file next to the old one and then takes its place, so a failure leaves the old one whole.
bool save_inventory(const char *path, const struct inventory *inventory);

#endif
