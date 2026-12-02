// Keeps a date as a record of day, month and year, checks it, and moves it forward one day at a time.
#include "../input.h"

struct date {
    long day, month, year;
};

bool is_leap_year(long year);
long days_in_month(long month, long year);
bool is_valid(struct date date);
bool read_date(const char *prompt, struct date *date);
void move_to_next_day(struct date *date);
struct date days_later(struct date date, long days);

int main(void) {
    struct date opened;
    long days;
    if (!read_date("When was the yoghurt opened, as day month year?", &opened) ||
        !read_number("How many days does it last?", 0, 100000, &days))
        return 1;
    struct date last = days_later(opened, days);
    printf("Opened on %04ld-%02ld-%02ld, it lasts until %04ld-%02ld-%02ld\n", opened.year, opened.month,
           opened.day, last.year, last.month, last.day);
    return 0;
}

bool is_leap_year(long year) {
    return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
}

long days_in_month(long month, long year) {
    const int days[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    return month == 2 && is_leap_year(year) ? 29 : days[month - 1];
}

// The Gregorian calendar starts in 1582, so the first whole year is 1583.
bool is_valid(struct date date) {
    return date.year >= 1583 && date.year <= 9999 && date.month >= 1 && date.month <= 12 && date.day >= 1 &&
           date.day <= days_in_month(date.month, date.year);
}

bool read_date(const char *prompt, struct date *date) {
    printf("%s\n", prompt);
    if (scanf("%ld %ld %ld", &date->day, &date->month, &date->year) != 3 || !is_valid(*date)) {
        fprintf(stderr, "Type a date that exists, from 1583 to 9999, such as 29 2 2024\n");
        return false;
    }
    return true;
}

void move_to_next_day(struct date *date) {
    date->day++;
    if (date->day > days_in_month(date->month, date->year)) {
        date->day = 1;
        date->month++;
    }
    if (date->month > 12) {
        date->month = 1;
        date->year++;
    }
}

struct date days_later(struct date date, long days) {
    while (days-- > 0)
        move_to_next_day(&date);
    return date;
}
