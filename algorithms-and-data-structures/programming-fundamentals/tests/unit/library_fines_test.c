// Unit tests of library_fines.c, from the structs list.
#define main library_fines_main
#include "../../c-exercises/structs/library_fines.c"
#undef main
#include "../check.h"
#include <time.h>

// The difference between two day numbers is the difference that gmtime() sees, from 1970 to 2400.
static void test_day_number(void) {
    const long first = day_number((struct date){1, 1, 1970});
    for (time_t day = 0; day < 157000; day++) {
        time_t seconds = day * 86400;
        const struct tm *reference = gmtime(&seconds);
        struct date date = {reference->tm_mday, reference->tm_mon + 1, reference->tm_year + 1900};
        CHECK(day_number(date) - first == day);
    }
}

static void test_fine(void) {
    struct loan loan = {"Ms Placed", {"How to Find Things", 30}, {28, 2, 2024}, {28, 2, 2024}};
    CHECK(days_late(&loan) == 0 && fine(&loan) == 0);
    loan.returned = (struct date){1, 2, 2024}; // before the due date
    CHECK(days_late(&loan) == 0 && fine(&loan) == 0);
    loan.returned = (struct date){1, 3, 2024}; // across 29 February
    CHECK(days_late(&loan) == 2 && fine(&loan) == 2 * FINE_PER_DAY);
    loan.returned = (struct date){28, 2, 2025}; // never more than the price
    CHECK(days_late(&loan) == 366 && fine(&loan) == 30);
}

int main(void) {
    test_day_number();
    test_fine();
    return report("library_fines.c");
}
