#include "inventory.h"
#include <ctype.h>
#include <stddef.h>
#include <string.h>

static int index_of(const struct inventory *inventory, int code) {
    for (int i = 0; i < inventory->count; i++)
        if (inventory->items[i].code == code)
            return i;
    return -1;
}

static bool same_place(struct place a, struct place b) {
    return a.shelf == b.shelf && a.slot == b.slot;
}

static bool is_place_in_use(const struct inventory *inventory, struct place place) {
    for (int i = 0; i < inventory->count; i++)
        if (same_place(inventory->items[i].place, place))
            return true;
    return false;
}

// Negative, zero or positive, as strcmp(), without telling upper case from lower case.
static int compare_text(const char *a, const char *b) {
    while (*a != '\0' && tolower((unsigned char)*a) == tolower((unsigned char)*b)) {
        a++;
        b++;
    }
    return tolower((unsigned char)*a) - tolower((unsigned char)*b);
}

static bool goes_before(const struct item *a, const struct item *b, enum order order) {
    int names;
    switch (order) {
    case BY_NAME:
        names = compare_text(a->name, b->name);
        return names != 0 ? names < 0 : a->code < b->code;
    case BY_VALUE: // the most valuable first
        if (item_value(a) != item_value(b))
            return item_value(a) > item_value(b);
        return a->code < b->code;
    default:
        return a->code < b->code;
    }
}

void clear_inventory(struct inventory *inventory) {
    inventory->count = 0;
}

bool is_valid_item(const struct item *item) {
    return item->code >= 1 && item->code <= MAXIMUM_CODE && item->name[0] != '\0' && item->quantity >= 0 &&
           item->quantity <= MAXIMUM_QUANTITY && item->minimum >= 0 && item->minimum <= MAXIMUM_QUANTITY &&
           item->price >= 0 && item->price <= MAXIMUM_PRICE && item->place.shelf >= 'A' &&
           item->place.shelf <= 'Z' && item->place.slot >= 1 && item->place.slot <= MAXIMUM_SLOT;
}

enum result add_item(struct inventory *inventory, struct item item) {
    if (!is_valid_item(&item))
        return INVALID_ITEM;
    if (inventory->count == MAXIMUM_ITEMS)
        return INVENTORY_FULL;
    if (index_of(inventory, item.code) >= 0)
        return CODE_IN_USE;
    if (is_place_in_use(inventory, item.place))
        return PLACE_IN_USE;
    inventory->items[inventory->count++] = item;
    return DONE;
}

enum result remove_item(struct inventory *inventory, int code) {
    int index = index_of(inventory, code);
    if (index < 0)
        return NO_SUCH_ITEM;
    for (int i = index; i < inventory->count - 1; i++)
        inventory->items[i] = inventory->items[i + 1];
    inventory->count--;
    return DONE;
}

const struct item *find_item(const struct inventory *inventory, int code) {
    int index = index_of(inventory, code);
    return index < 0 ? NULL : &inventory->items[index];
}

enum result receive_units(struct inventory *inventory, int code, int units) {
    int index = index_of(inventory, code);
    if (index < 0)
        return NO_SUCH_ITEM;
    if (units < 1)
        return INVALID_AMOUNT;
    if (units > MAXIMUM_QUANTITY - inventory->items[index].quantity)
        return TOO_MANY_UNITS;
    inventory->items[index].quantity += units;
    return DONE;
}

enum result withdraw_units(struct inventory *inventory, int code, int units) {
    int index = index_of(inventory, code);
    if (index < 0)
        return NO_SUCH_ITEM;
    if (units < 1)
        return INVALID_AMOUNT;
    if (units > inventory->items[index].quantity)
        return NOT_ENOUGH_UNITS;
    inventory->items[index].quantity -= units;
    return DONE;
}

bool is_running_low(const struct item *item) {
    return item->quantity < item->minimum;
}

bool name_contains(const struct item *item, const char *text) {
    size_t length = strlen(text);
    for (const char *start = item->name; strlen(start) >= length; start++) {
        size_t i = 0;
        while (i < length && tolower((unsigned char)start[i]) == tolower((unsigned char)text[i]))
            i++;
        if (i == length)
            return true;
    }
    return false;
}

long long item_value(const struct item *item) {
    return (long long)item->quantity * item->price;
}

long long total_value(const struct inventory *inventory) {
    long long total = 0;
    for (int i = 0; i < inventory->count; i++)
        total += item_value(&inventory->items[i]);
    return total;
}

// Insertion sort: each item moves back past the ones that go after it.
void sort_items(struct inventory *inventory, enum order order) {
    for (int i = 1; i < inventory->count; i++) {
        struct item moving = inventory->items[i];
        int j = i;
        while (j > 0 && goes_before(&moving, &inventory->items[j - 1], order)) {
            inventory->items[j] = inventory->items[j - 1];
            j--;
        }
        inventory->items[j] = moving;
    }
}

const char *describe(enum result result) {
    switch (result) {
    case DONE:
        return "Done.";
    case INVENTORY_FULL:
        return "The inventory is full. Remove an item first.";
    case CODE_IN_USE:
        return "Another item has this code. Choose another one.";
    case PLACE_IN_USE:
        return "Another item is in this place. Choose another shelf or slot.";
    case INVALID_ITEM:
        return "The item has a value outside its limits.";
    case NO_SUCH_ITEM:
        return "No item has this code. List the items to see their codes.";
    case INVALID_AMOUNT:
        return "Type at least 1 unit.";
    case NOT_ENOUGH_UNITS:
        return "There are not that many units. Nothing was taken out.";
    case TOO_MANY_UNITS:
        return "That is more than the inventory can hold of one item. Nothing was put in.";
    }
    return "Unknown result.";
}
