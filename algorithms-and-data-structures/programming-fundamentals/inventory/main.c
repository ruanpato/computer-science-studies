// The terminal program: a menu over the operations of inventory.h and storage.h.
#define _POSIX_C_SOURCE 200809L // isatty() and fileno()
#include "storage.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#define RED "31"
#define GREEN "32"
#define YELLOW "33"
#define BOLD "1"

struct session {
    struct inventory inventory;
    char path[FILENAME_MAX]; // empty until there is a file
    bool changed;            // since the last save
};

static bool colour; // whether the output has colours
static bool echo;   // whether to print what is read: nobody sees it when it does not come from a keyboard

// ---------------------------------------------------------------- output

static void start_colour(const char *code) {
    if (colour)
        printf("\033[%sm", code);
}

static void end_colour(void) {
    if (colour)
        printf("\033[0m");
}

static void say(const char *code, const char *text) {
    start_colour(code);
    printf("%s", text);
    end_colour();
    printf("\n");
}

static void say_result(enum result result) {
    say(result == DONE ? GREEN : RED, describe(result));
}

// Prints the text and spaces up to the width. In UTF-8 only the first byte of a character does not start with
// the bits 10, so counting those bytes counts the characters.
static void print_padded(const char *text, int width) {
    for (const char *c = text; *c != '\0'; c++)
        width -= ((unsigned char)*c & 0xC0) != 0x80;
    printf("%s%*s", text, width > 0 ? width : 0, "");
}

static void print_money(long long cents, int width) {
    char text[32];
    snprintf(text, sizeof text, "%lld.%02lld", cents / 100, cents % 100);
    printf("%*s", width, text);
}

static void print_heading(void) {
    start_colour(BOLD);
    printf("%4s  ", "Code");
    print_padded("Name", NAME_SIZE - 1);
    printf("  %-5s  %7s  %7s  %9s  %13s", "Place", "Units", "Minimum", "Price", "Value");
    end_colour();
    printf("\n");
}

static void print_item(const struct item *item) {
    char place[8];
    snprintf(place, sizeof place, "%c%d", item->place.shelf, item->place.slot);
    if (is_running_low(item))
        start_colour(YELLOW);
    printf("%4d  ", item->code);
    print_padded(item->name, NAME_SIZE - 1);
    printf("  %-5s  %7d  %7d  ", place, item->quantity, item->minimum);
    print_money(item->price, 9);
    printf("  ");
    print_money(item_value(item), 13);
    if (is_running_low(item))
        printf("  low");
    end_colour();
    printf("\n");
}

static void print_menu(const struct session *session) {
    printf("\n");
    start_colour(BOLD);
    printf("%d %s, worth ", session->inventory.count, session->inventory.count == 1 ? "item" : "items");
    print_money(total_value(&session->inventory), 0);
    printf("%s", session->changed ? " (not saved)" : "");
    end_colour();
    printf("\n  1 list     2 add     3 find           4 receive units   5 withdraw units\n"
           "  6 remove   7 sort    8 running low    9 save            0 quit\n");
}

// ---------------------------------------------------------------- input

// Reads a line without its '\n'. An empty line goes back to the menu, so it answers false, as the end of the
// input does; a line that does not fit is asked for again.
static bool ask(const char *question, char *answer, size_t size) {
    for (;;) {
        printf("%s ", question);
        fflush(stdout);
        if (fgets(answer, (int)size, stdin) == NULL) {
            answer[0] = '\0';
            printf("\n");
            return false;
        }
        bool whole = strchr(answer, '\n') != NULL || feof(stdin);
        answer[strcspn(answer, "\r\n")] = '\0';
        if (echo)
            printf("%s\n", answer);
        if (whole)
            return answer[0] != '\0';
        for (int c = getchar(); c != '\n' && c != EOF;)
            c = getchar();
        say(RED, "That is too long. Type it again, shorter.");
    }
}

static bool ask_name(const char *question, char *name) {
    char answer[LINE_SIZE];
    while (ask(question, answer, sizeof answer)) {
        if (strlen(answer) < NAME_SIZE) {
            strcpy(name, answer);
            return true;
        }
        say(RED, "The name is too long. Type at most 30 characters, or nothing to go back.");
    }
    return false;
}

static bool ask_number(const char *question, long minimum, long maximum, int *number) {
    char answer[LINE_SIZE];
    long value;
    while (ask(question, answer, sizeof answer)) {
        if (parse_number(answer, minimum, maximum, &value)) {
            *number = (int)value;
            return true;
        }
        start_colour(RED);
        printf("Type a whole number from %ld to %ld, or nothing to go back.", minimum, maximum);
        end_colour();
        printf("\n");
    }
    return false;
}

static bool ask_price(const char *question, long *cents) {
    char answer[LINE_SIZE];
    while (ask(question, answer, sizeof answer)) {
        if (parse_price(answer, cents))
            return true;
        say(RED, "Type a price up to 100000, such as 12.50, or nothing to go back.");
    }
    return false;
}

static bool ask_place(const char *question, struct place *place) {
    char answer[LINE_SIZE];
    while (ask(question, answer, sizeof answer)) {
        if (parse_place(answer, place))
            return true;
        say(RED, "Type a shelf from A to Z and a slot from 1 to 99, such as B12, or nothing to go back.");
    }
    return false;
}

static bool ask_yes(const char *question) {
    char answer[LINE_SIZE];
    return ask(question, answer, sizeof answer) && (answer[0] == 'y' || answer[0] == 'Y');
}

// ---------------------------------------------------------------- the options of the menu

static void list_items(const struct inventory *inventory) {
    if (inventory->count == 0) {
        printf("The inventory is empty. Add an item with 2.\n");
        return;
    }
    print_heading();
    for (int i = 0; i < inventory->count; i++)
        print_item(&inventory->items[i]);
}

static void list_items_with(const struct inventory *inventory, const char *text) {
    int found = 0;
    for (int i = 0; i < inventory->count; i++)
        if (name_contains(&inventory->items[i], text)) {
            if (found++ == 0)
                print_heading();
            print_item(&inventory->items[i]);
        }
    if (found == 0)
        printf("No name has \"%s\" in it.\n", text);
}

static void list_items_running_low(const struct inventory *inventory) {
    int found = 0;
    for (int i = 0; i < inventory->count; i++)
        if (is_running_low(&inventory->items[i])) {
            if (found++ == 0)
                print_heading();
            print_item(&inventory->items[i]);
        }
    if (found == 0)
        printf("No item is below its minimum.\n");
}

static void add(struct session *session) {
    struct item item;
    enum result result;
    if (session->inventory.count == MAXIMUM_ITEMS) {
        say_result(INVENTORY_FULL);
        return;
    }
    if (!ask_number("Code (1 to 9999):", 1, MAXIMUM_CODE, &item.code))
        return;
    if (find_item(&session->inventory, item.code) != NULL) {
        say_result(CODE_IN_USE);
        return;
    }
    if (!ask_name("Name:", item.name) || !ask_number("Units:", 0, MAXIMUM_QUANTITY, &item.quantity) ||
        !ask_number("Minimum units:", 0, MAXIMUM_QUANTITY, &item.minimum) ||
        !ask_price("Price of one unit:", &item.price))
        return;
    do {
        if (!ask_place("Place, such as B12:", &item.place))
            return;
        result = add_item(&session->inventory, item);
        say_result(result);
    } while (result == PLACE_IN_USE);
    session->changed = session->changed || result == DONE;
}

static void change_units(struct session *session, enum result (*change)(struct inventory *, int, int)) {
    int code, units;
    if (!ask_number("Code:", 1, MAXIMUM_CODE, &code))
        return;
    const struct item *item = find_item(&session->inventory, code);
    if (item == NULL) {
        say_result(NO_SUCH_ITEM);
        return;
    }
    printf("%s, units now: %d\n", item->name, item->quantity);
    if (!ask_number("How many units?", 1, MAXIMUM_QUANTITY, &units))
        return;
    enum result result = change(&session->inventory, code, units);
    session->changed = session->changed || result == DONE;
    say_result(result);
    if (result == DONE) {
        print_heading();
        print_item(item);
    }
}

static void remove_one(struct session *session) {
    int code;
    if (!ask_number("Code:", 1, MAXIMUM_CODE, &code))
        return;
    const struct item *item = find_item(&session->inventory, code);
    if (item == NULL) {
        say_result(NO_SUCH_ITEM);
        return;
    }
    print_heading();
    print_item(item);
    if (!ask_yes("Remove this item? (y/n)")) {
        printf("Nothing was removed.\n");
        return;
    }
    session->changed = true;
    say_result(remove_item(&session->inventory, code));
}

static void sort(struct session *session) {
    int order;
    if (!ask_number("Sort by 1 code, 2 name or 3 value?", 1, 3, &order))
        return;
    sort_items(&session->inventory, order == 1 ? BY_CODE : order == 2 ? BY_NAME : BY_VALUE);
    session->changed = true;
    list_items(&session->inventory);
}

static bool save(struct session *session) {
    if (session->path[0] == '\0' && !ask("Name of the file:", session->path, sizeof session->path))
        return false;
    if (!save_inventory(session->path, &session->inventory)) {
        say(RED, "The file could not be written. Check its folder, and save again.");
        return false;
    }
    session->changed = false;
    start_colour(GREEN);
    printf("Saved in %s.", session->path);
    end_colour();
    printf("\n");
    return true;
}

// Returns whether the program can end.
static bool leave(struct session *session) {
    char answer[LINE_SIZE];
    while (session->changed) {
        if (!ask("There are changes that were not saved. Save them? (y/n)", answer, sizeof answer))
            return false;
        if (answer[0] == 'n' || answer[0] == 'N')
            break;
        if ((answer[0] == 'y' || answer[0] == 'Y') && !save(session))
            return false;
    }
    printf("Bye!\n");
    return true;
}

// Returns whether the user chose to quit, and not because the input ended.
static bool run(struct session *session) {
    char answer[LINE_SIZE];
    int option;
    for (;;) {
        print_menu(session);
        if (!ask_number("Option:", 0, 9, &option)) {
            if (feof(stdin) || ferror(stdin))
                return false;
            continue;
        }
        switch (option) {
        case 1:
            list_items(&session->inventory);
            break;
        case 2:
            add(session);
            break;
        case 3:
            if (ask("Part of the name:", answer, sizeof answer))
                list_items_with(&session->inventory, answer);
            break;
        case 4:
            change_units(session, receive_units);
            break;
        case 5:
            change_units(session, withdraw_units);
            break;
        case 6:
            remove_one(session);
            break;
        case 7:
            sort(session);
            break;
        case 8:
            list_items_running_low(&session->inventory);
            break;
        case 9:
            save(session);
            break;
        case 0:
            if (leave(session))
                return true;
            break;
        }
    }
}

// ---------------------------------------------------------------- start

static const char usage[] =
    "Usage: inventory [--no-color] [file]\n"
    "\n"
    "Keeps the items of a storeroom: what there is, how many, where and for how much.\n"
    "With a file, it starts with the items in it, and saves them there. The file is\n"
    "created by the first save when it does not exist.\n"
    "\n"
    "  --no-color   plain output (also NO_COLOR=1)\n"
    "  --help       this text\n";

static bool open_file(struct session *session) {
    int line = 0;
    switch (load_inventory(session->path, &session->inventory, &line)) {
    case FILE_READY:
        printf("Read %s.\n", session->path);
        return true;
    case FILE_MISSING:
        printf("%s does not exist yet. Saving creates it.\n", session->path);
        return true;
    case FILE_UNREADABLE:
        fprintf(stderr, "%s cannot be read. Check its permissions, or give another file.\n", session->path);
        return false;
    case FILE_INVALID:
        fprintf(stderr,
                "%s: line %d is not an item, or repeats a code or a place.\n"
                "A line looks like 7;12;5;3.50;B12;Rubber duck\n",
                session->path, line);
        return false;
    }
    return false;
}

int main(int argc, char *argv[]) {
    struct session session;
    const char *no_color = getenv("NO_COLOR");
    clear_inventory(&session.inventory);
    session.path[0] = '\0';
    session.changed = false;
    colour = isatty(fileno(stdout)) && (no_color == NULL || no_color[0] == '\0');
    echo = !isatty(fileno(stdin));

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--help") == 0) {
            printf("%s", usage);
            return 0;
        }
        if (strcmp(argv[i], "--no-color") == 0) {
            colour = false;
        } else if (argv[i][0] == '-' || session.path[0] != '\0' || strlen(argv[i]) >= sizeof session.path) {
            fprintf(stderr, "Unexpected argument: %s\n\n%s", argv[i], usage);
            return 2;
        } else {
            strcpy(session.path, argv[i]);
        }
    }
    if (session.path[0] != '\0' && !open_file(&session))
        return 1;
    if (!run(&session)) {
        fflush(stdout);
        if (session.changed)
            fprintf(stderr, "The input ended, and the changes since the last save were lost.\n");
        return session.changed ? 1 : 0;
    }
    return 0;
}
