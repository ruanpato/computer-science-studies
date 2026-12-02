// Splits the bill of a pirate tavern, tip included, in whole gold coins. share() returns what each one pays
// and gives the coins that are still missing through a pointer.
#include "../input.h"

long tip(long bill, long percent);
long share(long total, long people, long *missing);
void print_shares(long total, long people);

int main(void) {
    long bill, percent, people;
    if (!read_number("How many gold coins is the bill?", 1, 1000000, &bill) ||
        !read_number("Tip, in percent:", 0, 100, &percent) ||
        !read_number("How many pirates are at the table?", 1, 1000, &people))
        return 1;
    printf("Tip: %ld\n", tip(bill, percent));
    print_shares(bill + tip(bill, percent), people);
    return 0;
}

// The tip is rounded up: nobody cuts a gold coin in front of the cook.
long tip(long bill, long percent) {
    return (bill * percent + 99) / 100;
}

long share(long total, long people, long *missing) {
    *missing = total % people;
    return total / people;
}

void print_shares(long total, long people) {
    long missing;
    long each = share(total, people, &missing);
    printf("Total: %ld\n", total);
    printf("Pirates who pay %ld: %ld\n", each, people - missing);
    if (missing > 0)
        printf("Pirates who pay %ld: %ld\n", each + 1, missing);
}
