// Computes the fines of a library. Each loan is a record with two others inside it, the book and the dates,
// and the loans are in an array.
#include "../input.h"
#define MAXIMUM_LOANS 50
#define FINE_PER_DAY 2

struct book {
    char title[31];
    long price;
};

struct date {
    long day, month, year;
};

struct loan {
    char reader[21];
    struct book book;
    struct date due;
    struct date returned;
};

bool is_leap_year(long year);
long days_in_month(long month, long year);
long day_number(struct date date);
bool read_date(const char *prompt, struct date *date);
bool read_loan(struct loan *loan);
long days_late(const struct loan *loan);
long fine(const struct loan *loan);
long print_fines(const struct loan loans[], int count);

int main(void) {
    struct loan loans[MAXIMUM_LOANS];
    long count;
    if (!read_number("How many loans came back?", 1, MAXIMUM_LOANS, &count))
        return 1;
    for (int i = 0; i < count; i++)
        if (!read_loan(&loans[i]))
            return 1;
    printf("Total: %ld coins\n", print_fines(loans, (int)count));
    return 0;
}

bool is_leap_year(long year) {
    return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
}

long days_in_month(long month, long year) {
    const int days[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    return month == 2 && is_leap_year(year) ? 29 : days[month - 1];
}

// Counts the days from the start of year 1, in the Gregorian calendar, so that dates can be subtracted.
long day_number(struct date date) {
    long past_years = date.year - 1;
    long days = past_years * 365 + past_years / 4 - past_years / 100 + past_years / 400 + date.day;
    for (long month = 1; month < date.month; month++)
        days += days_in_month(month, date.year);
    return days;
}

bool read_date(const char *prompt, struct date *date) {
    printf("%s\n", prompt);
    return read_number("Year:", 1583, 9999, &date->year) && read_number("Month:", 1, 12, &date->month) &&
           read_number("Day:", 1, days_in_month(date->month, date->year), &date->day);
}

bool read_loan(struct loan *loan) {
    return read_text("Reader:", loan->reader, sizeof loan->reader) &&
           read_text("Title of the book:", loan->book.title, sizeof loan->book.title) &&
           read_number("Price of the book, in coins:", 1, 100000, &loan->book.price) &&
           read_date("Due date", &loan->due) && read_date("Date of return", &loan->returned);
}

long days_late(const struct loan *loan) {
    long days = day_number(loan->returned) - day_number(loan->due);
    return days > 0 ? days : 0;
}

// A book never costs more to return than to buy.
long fine(const struct loan *loan) {
    long amount = days_late(loan) * FINE_PER_DAY;
    return amount < loan->book.price ? amount : loan->book.price;
}

// Prints a line for each loan and returns the sum of the fines.
long print_fines(const struct loan loans[], int count) {
    long total = 0;
    printf("%-20s %-30s %9s %6s\n", "Reader", "Book", "Days late", "Fine");
    for (int i = 0; i < count; i++) {
        printf("%-20s %-30s %9ld %6ld\n", loans[i].reader, loans[i].book.title, days_late(&loans[i]),
               fine(&loans[i]));
        total += fine(&loans[i]);
    }
    return total;
}
