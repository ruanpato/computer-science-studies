#include <stdio.h>
#include <stdlib.h>
#define AT_LEAST_ZERO(x) (((x) > (0)) ? (x) : (0))

typedef struct student {
    int number;
    double final_mark;
} Student;

int digits(int number);
char letter_grade(double mark);

int main() {
    Student students[75];
    int i, bigDigit = 0, j;
    for (i = 0; i < 75; i++) {
        printf("Type the student number: ");
        scanf("%d", &students[i].number);
        bigDigit = digits(students[i].number);
        printf("Type the student's mark: ");
        scanf("%lf", &students[i].final_mark);
    }

    // Display
    printf("|----------------------");
    for (j = 0; j < AT_LEAST_ZERO(bigDigit - 11); j++)
        printf("-");
    printf("|\n| NUMBER    | GRADE    |\n");
    printf("|----------------------");
    for (j = 0; j < AT_LEAST_ZERO(bigDigit - 11); j++)
        printf("-");
    printf("|\n");
    for (i = 0; i < 75; i++) {
        printf("| %d", students[i].number);
        for (j = 0; j < AT_LEAST_ZERO(9 - bigDigit); j++)
            printf(" ");
        printf(" | %c        |\n", letter_grade(students[i].final_mark));
        printf("|----------------------");
        for (j = 0; j < AT_LEAST_ZERO(bigDigit - 11); j++)
            printf("-");
        printf("|\n");
    }

    return 0;
}

int digits(int number) {
    int count = 0;
    while (number != 0) {
        count++;
        number /= 10;
    }
    return count;
}

char letter_grade(double mark) {
    if (mark >= 0.0 && mark < 5)
        return 'D';
    if (mark >= 5.0 && mark < 7.0)
        return 'C';
    if (mark >= 7.0 && mark < 9.0)
        return 'B';
    if (mark >= 9.0 && mark <= 10)
        return 'A';
    return '?';
}