// Unit tests of the structs list, except for library_fines.c, which has a test of its own: two programs that
// declare the same record cannot be included in one file.
#define main segment_midpoint_main
#define point real_point
#include "../../c-exercises/structs/segment_midpoint.c"
#undef point
#undef main
#define main recipe_scaling_main
#include "../../c-exercises/structs/recipe_scaling.c"
#undef main
#define main days_later_main
#include "../../c-exercises/structs/days_later.c"
#undef main
#define main favourite_bands_main
#include "../../c-exercises/structs/favourite_bands.c"
#undef main
#define main rectangle_overlap_main
#include "../../c-exercises/structs/rectangle_overlap.c"
#undef main
#include "../check.h"
#include <time.h>

static void test_midpoint(void) {
    struct real_point a = {0, 0}, b = {3, 4};
    struct real_point middle = midpoint(a, b);
    CHECK(middle.x == 1.5 && middle.y == 2.0);
    CHECK(distance(a, b) == 5.0);
    CHECK(distance(a, middle) == distance(middle, b));
    CHECK(a.x == 0 && b.x == 3);
}

// scaled() leaves the record of the caller alone; scale() changes it.
static void test_recipe(void) {
    struct recipe soup = {"Stone soup", 2, 100, 10, 1};
    struct recipe larger = scaled(soup, 6);
    CHECK(soup.servings == 2 && soup.flour_grams == 100);
    CHECK(larger.servings == 6 && larger.flour_grams == 300 && larger.sugar_grams == 30 && larger.eggs == 3);
    CHECK(strcmp(larger.name, "Stone soup") == 0);
    scale(&soup, 6);
    CHECK(soup.servings == 6 && soup.flour_grams == 300);
}

// Walks one day at a time from 1970 to 2400 and compares each date with the one gmtime() gives.
static void test_dates(void) {
    struct date date = {1, 1, 1970};
    for (time_t day = 0; date.year < 2400; day++) {
        time_t seconds = day * 86400;
        const struct tm *reference = gmtime(&seconds);
        CHECK(date.day == reference->tm_mday && date.month == reference->tm_mon + 1 &&
              date.year == reference->tm_year + 1900);
        move_to_next_day(&date);
    }
    struct date start = {31, 12, 1999};
    CHECK(days_later(start, 0).day == 31);
    CHECK(days_later(start, 1).year == 2000);
    CHECK(start.year == 1999);
    CHECK(!is_valid((struct date){29, 2, 1900}) && is_valid((struct date){29, 2, 2000}));
    CHECK(!is_valid((struct date){31, 4, 2024}) && !is_valid((struct date){1, 13, 2024}));
}

static void test_bands(void) {
    const struct band bands[] = {{"Dust", "Rock", 3}, {"Rust", "Polka", 4}, {"Crust", "Rock", 5}};
    CHECK(find_band(bands, 3, "rust") == 1);
    CHECK(find_band(bands, 3, "Rus") == -1);
    CHECK(find_band(bands, 0, "Dust") == -1);
    CHECK(same_text("POLKA", "polka") && !same_text("polka", "polkas") && same_text("", ""));
}

static bool covers(struct rectangle rectangle, long x, long y) {
    return rectangle.lower_left.x <= x && x < rectangle.upper_right.x && rectangle.lower_left.y <= y &&
           y < rectangle.upper_right.y;
}

// Compares overlap() with counting, one by one, the unit squares that both rectangles cover.
static void test_rectangles(void) {
    const struct rectangle fixed = {{1, 1}, {4, 3}};
    for (long left = 0; left < 5; left++)
        for (long low = 0; low < 5; low++)
            for (long right = left + 1; right < 6; right++)
                for (long high = low + 1; high < 6; high++) {
                    struct rectangle other = {{left, low}, {right, high}}, shared = {{0, 0}, {0, 0}};
                    long squares = 0;
                    for (long x = 0; x < 6; x++)
                        for (long y = 0; y < 6; y++)
                            squares += covers(fixed, x, y) && covers(other, x, y);
                    CHECK(overlap(fixed, other, &shared) == (squares > 0));
                    CHECK(area(shared) == squares);
                    CHECK(overlap(other, fixed, &shared) == (squares > 0) && area(shared) == squares);
                }
}

int main(void) {
    test_midpoint();
    test_recipe();
    test_dates();
    test_bands();
    test_rectangles();
    return report("structs list");
}
