#include <stdio.h>

int main(void) {
    int school_year = 0, third_year_pupils = 0, books = 0, most_books = 0, no_writing = 0, likes_writing;
    scanf("%d", &school_year);
    most_books = books;
    while (school_year != 0) {
        scanf("%d %d", &books, &likes_writing);
        if (school_year == 3) {
            third_year_pupils++;
            if (likes_writing == 0)
                no_writing++;
        }
        if (school_year == 4 && books > most_books)
            most_books = books;
        scanf("%d", &school_year);
    }
    printf("Pupils in the third year: %d\nThe most books read by a pupil in the fourth year: %d\nPupils in "
           "the third year who do not like writing, approximately: %.0lf%%\n",
           third_year_pupils, most_books,
           no_writing * (((third_year_pupils * 100.0) / third_year_pupils) / third_year_pupils));
    return 0;
}
