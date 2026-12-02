// The records of an inventory and the operations on them. Nothing here reads the keyboard or prints.
#ifndef INVENTORY_H
#define INVENTORY_H

#include <stdbool.h>

#define MAXIMUM_ITEMS 100
#define NAME_SIZE 31 // counting the '\0'
#define MAXIMUM_CODE 9999
#define MAXIMUM_QUANTITY 1000000
#define MAXIMUM_PRICE 10000000 // in cents
#define MAXIMUM_SLOT 99

struct place {
    char shelf; // A to Z
    int slot;   // 1 to MAXIMUM_SLOT
};

struct item {
    int code;
    char name[NAME_SIZE];
    int quantity;
    int minimum; // below this quantity, the item is running low
    long price;  // of one unit, in cents
    struct place place;
};

struct inventory {
    struct item items[MAXIMUM_ITEMS];
    int count;
};

// What an operation answers; describe() puts it in words.
enum result {
    DONE,
    INVENTORY_FULL,
    CODE_IN_USE,
    PLACE_IN_USE,
    INVALID_ITEM,
    NO_SUCH_ITEM,
    INVALID_AMOUNT,
    NOT_ENOUGH_UNITS,
    TOO_MANY_UNITS
};

enum order { BY_CODE, BY_NAME, BY_VALUE };

void clear_inventory(struct inventory *inventory);
bool is_valid_item(const struct item *item);
enum result add_item(struct inventory *inventory, struct item item);
enum result remove_item(struct inventory *inventory, int code);

// Returns the address of the item in the inventory, or NULL. It is valid until an item is added, removed or
// moved by a sort.
const struct item *find_item(const struct inventory *inventory, int code);

enum result receive_units(struct inventory *inventory, int code, int units);
enum result withdraw_units(struct inventory *inventory, int code, int units);

bool is_running_low(const struct item *item);
bool name_contains(const struct item *item, const char *text);
long long item_value(const struct item *item);
long long total_value(const struct inventory *inventory);
void sort_items(struct inventory *inventory, enum order order);

const char *describe(enum result result);

#endif
