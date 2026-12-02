// Unit tests of the records and of the file of the inventory. Run it in the folder of the area.
#include "../../tests/check.h"
#include "../storage.h"
#include <string.h>
#define TEST_FILE "build/inventory/test.txt"

static struct item make_item(int code, const char *name, int quantity, int minimum, long price, char shelf,
                             int slot) {
    struct item item = {code, "", quantity, minimum, price, {shelf, slot}};
    strcpy(item.name, name);
    return item;
}

static struct inventory sample(void) {
    struct inventory inventory;
    clear_inventory(&inventory);
    CHECK(add_item(&inventory, make_item(3, "Banana peel", 10, 20, 40, 'A', 1)) == DONE);
    CHECK(add_item(&inventory, make_item(1, "cardboard shark", 2, 1, 8990, 'A', 2)) == DONE);
    CHECK(add_item(&inventory, make_item(2, "Anvil", 1, 1, 100000, 'B', 1)) == DONE);
    return inventory;
}

static void test_add(void) {
    struct inventory inventory = sample();
    CHECK(add_item(&inventory, make_item(3, "Twin", 1, 1, 1, 'C', 1)) == CODE_IN_USE);
    CHECK(add_item(&inventory, make_item(9, "Squatter", 1, 1, 1, 'A', 2)) == PLACE_IN_USE);
    CHECK(add_item(&inventory, make_item(0, "Zero", 1, 1, 1, 'C', 1)) == INVALID_ITEM);
    CHECK(add_item(&inventory, make_item(9, "", 1, 1, 1, 'C', 1)) == INVALID_ITEM);
    CHECK(add_item(&inventory, make_item(9, "Hole", -1, 1, 1, 'C', 1)) == INVALID_ITEM);
    CHECK(add_item(&inventory, make_item(9, "Lost", 1, 1, 1, '?', 1)) == INVALID_ITEM);
    CHECK(inventory.count == 3);
}

static void test_full(void) {
    struct inventory inventory;
    clear_inventory(&inventory);
    for (int i = 0; i < MAXIMUM_ITEMS; i++)
        CHECK(add_item(&inventory, make_item(i + 1, "Sock", 1, 1, 1, (char)('A' + i / 99), i % 99 + 1)) ==
              DONE);
    CHECK(add_item(&inventory, make_item(999, "One more sock", 1, 1, 1, 'Z', 1)) == INVENTORY_FULL);
    CHECK(remove_item(&inventory, 1) == DONE);
    CHECK(add_item(&inventory, make_item(999, "One more sock", 1, 1, 1, 'Z', 1)) == DONE);
}

static void test_remove(void) {
    struct inventory inventory = sample();
    CHECK(remove_item(&inventory, 7) == NO_SUCH_ITEM && inventory.count == 3);
    CHECK(remove_item(&inventory, 1) == DONE && inventory.count == 2);
    CHECK(find_item(&inventory, 1) == NULL);
    CHECK(inventory.items[0].code == 3 && inventory.items[1].code == 2);
    CHECK(remove_item(&inventory, 2) == DONE && remove_item(&inventory, 3) == DONE && inventory.count == 0);
}

static void test_units(void) {
    struct inventory inventory = sample();
    CHECK(withdraw_units(&inventory, 3, 11) == NOT_ENOUGH_UNITS && find_item(&inventory, 3)->quantity == 10);
    CHECK(withdraw_units(&inventory, 3, 10) == DONE && find_item(&inventory, 3)->quantity == 0);
    CHECK(receive_units(&inventory, 3, 20) == DONE && find_item(&inventory, 3)->quantity == 20);
    CHECK(!is_running_low(find_item(&inventory, 3)));
    CHECK(withdraw_units(&inventory, 3, 1) == DONE && is_running_low(find_item(&inventory, 3)));
    CHECK(receive_units(&inventory, 3, MAXIMUM_QUANTITY) == TOO_MANY_UNITS);
    CHECK(receive_units(&inventory, 3, 0) == INVALID_AMOUNT &&
          withdraw_units(&inventory, 3, -5) == INVALID_AMOUNT);
    CHECK(receive_units(&inventory, 8, 1) == NO_SUCH_ITEM &&
          withdraw_units(&inventory, 8, 1) == NO_SUCH_ITEM);
}

static void test_values(void) {
    struct inventory inventory = sample();
    CHECK(total_value(&inventory) == 10 * 40 + 2 * 8990 + 100000);
    struct item richest = make_item(5, "Moon", MAXIMUM_QUANTITY, 0, MAXIMUM_PRICE, 'Z', 9);
    CHECK(item_value(&richest) == 10000000000000LL);
}

static void test_search(void) {
    struct item duck = make_item(1, "Rubber Duck", 1, 1, 1, 'A', 1);
    CHECK(name_contains(&duck, "duck") && name_contains(&duck, "RUB") && name_contains(&duck, "r d"));
    CHECK(!name_contains(&duck, "ducks") && !name_contains(&duck, "Rubber Duck, menacing"));
}

static void test_sort(void) {
    struct inventory inventory = sample();
    sort_items(&inventory, BY_CODE);
    CHECK(inventory.items[0].code == 1 && inventory.items[1].code == 2 && inventory.items[2].code == 3);
    sort_items(&inventory, BY_NAME);
    CHECK(inventory.items[0].code == 2 && inventory.items[1].code == 3 && inventory.items[2].code == 1);
    sort_items(&inventory, BY_VALUE);
    CHECK(inventory.items[0].code == 2 && inventory.items[1].code == 1 && inventory.items[2].code == 3);
}

static void test_parse(void) {
    long number = -7;
    struct place place;
    CHECK(parse_number("42", 1, 100, &number) && number == 42);
    CHECK(!parse_number("42x", 1, 100, &number) && !parse_number("", 1, 100, &number));
    CHECK(!parse_number(" 42", 1, 100, &number) && !parse_number("-", -9, 9, &number));
    CHECK(!parse_number("101", 1, 100, &number) && !parse_number("99999999999999999999", 1, 100, &number));
    CHECK(number == 42);
    CHECK(parse_price("12", &number) && number == 1200);
    CHECK(parse_price("12.5", &number) && number == 1250);
    CHECK(parse_price("0.05", &number) && number == 5);
    CHECK(parse_price("100000.00", &number) && number == MAXIMUM_PRICE);
    CHECK(!parse_price("100000.01", &number) && !parse_price("999999999999999999999", &number));
    CHECK(!parse_price("", &number) && !parse_price(".5", &number) && !parse_price("1.", &number));
    CHECK(!parse_price("1.234", &number) && !parse_price("1.2.3", &number) && !parse_price("-1", &number));
    CHECK(parse_place("b12", &place) && place.shelf == 'B' && place.slot == 12);
    CHECK(!parse_place("B", &place) && !parse_place("12", &place) && !parse_place("B100", &place));
    CHECK(!parse_place("", &place));
}

static void test_parse_item(void) {
    struct item item;
    CHECK(parse_item("7;12;5;3.50;B12;Rubber duck; the second", &item));
    CHECK(item.code == 7 && item.quantity == 12 && item.minimum == 5 && item.price == 350);
    CHECK(item.place.shelf == 'B' && item.place.slot == 12);
    CHECK(strcmp(item.name, "Rubber duck; the second") == 0);
    CHECK(!parse_item("7;12;5;3.50;B12", &item) && !parse_item("7;12;5;3.50;B12;", &item));
    CHECK(!parse_item("7;12;5;3.50;B12;A name with more than thirty characters", &item));
    CHECK(!parse_item("seven;12;5;3.50;B12;Duck", &item) && !parse_item("", &item));
}

// What is saved is what is read back, field by field.
static void test_file(void) {
    struct inventory saved = sample(), read;
    int line;
    clear_inventory(&read);
    CHECK(save_inventory(TEST_FILE, &saved));
    CHECK(load_inventory(TEST_FILE, &read, &line) == FILE_READY && read.count == saved.count);
    for (int i = 0; i < saved.count; i++) {
        const struct item *a = &saved.items[i], *b = &read.items[i];
        CHECK(a->code == b->code && a->quantity == b->quantity && a->minimum == b->minimum);
        CHECK(a->price == b->price && a->place.shelf == b->place.shelf && a->place.slot == b->place.slot);
        CHECK(strcmp(a->name, b->name) == 0);
    }
    remove(TEST_FILE);
    CHECK(load_inventory(TEST_FILE, &read, &line) == FILE_MISSING && read.count == saved.count);
    CHECK(!save_inventory("build/no-such-folder/test.txt", &saved));
}

static enum file_result load_text(const char *text, struct inventory *inventory, int *line) {
    FILE *file = fopen(TEST_FILE, "w");
    if (file == NULL)
        return FILE_UNREADABLE;
    fputs(text, file);
    fclose(file);
    enum file_result result = load_inventory(TEST_FILE, inventory, line);
    remove(TEST_FILE);
    return result;
}

// Comments, empty lines, CRLF and a last line without its end are fine; anything else names its line.
static void test_file_lines(void) {
    struct inventory inventory;
    int line;
    clear_inventory(&inventory);
    CHECK(load_text("# items\n\n1;1;1;1;A1;Duck\r\n2;1;1;1;A2;Sock", &inventory, &line) == FILE_READY);
    CHECK(inventory.count == 2 && strcmp(inventory.items[0].name, "Duck") == 0);
    CHECK(load_text("1;1;1;1;A1;Duck\n1;1;1;1;A2;Same code\n", &inventory, &line) == FILE_INVALID &&
          line == 2);
    CHECK(load_text("1;1;1;1;A1;Duck\n2;1;1;1;A1;Same place\n", &inventory, &line) == FILE_INVALID &&
          line == 2);
    CHECK(load_text("# items\n\nduck\n", &inventory, &line) == FILE_INVALID && line == 3);
    CHECK(inventory.count == 2);
    CHECK(load_text("", &inventory, &line) == FILE_READY && inventory.count == 0);
}

int main(void) {
    test_add();
    test_full();
    test_remove();
    test_units();
    test_values();
    test_search();
    test_sort();
    test_parse();
    test_parse_item();
    test_file();
    test_file_lines();
    return report("inventory");
}
