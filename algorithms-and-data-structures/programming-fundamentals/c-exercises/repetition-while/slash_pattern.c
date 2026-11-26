#include <stdio.h>
int main(void) {
    int remaining = 8, spaces = 8, rows = 1;
    char stroke = '/';
    printf("+/\\");
    while (remaining--) {
        printf("%c", stroke);
        if (stroke == '/')
            stroke = '\\';
        else if (stroke == '\\')
            stroke = '/';
    }
    printf("+\n |");
    stroke = ' ';
    while (spaces--) {
        printf("%c", stroke);
        if (spaces == 0)
            printf("| \n");
    }
    printf("+/\\");
    remaining = 8;
    stroke = '/';
    while (remaining--) {
        printf("%c", stroke);
        if (stroke == '/')
            stroke = '\\';
        else if (stroke == '\\')
            stroke = '/';
    }
    printf("+\n+/");
    remaining = 9;
    stroke = '\\';
    while (remaining--) {
        printf("%c", stroke);
        if (stroke == '/')
            stroke = '\\';
        else if (stroke == '\\')
            stroke = '/';
    }
    printf("+\n |");
    stroke = ' ';
    spaces = 8;
    rows = 0;
    while (spaces--) {
        printf("%c", stroke);
        if (spaces == 0) {
            printf("| \n");
            rows++;
            if (rows != 5) {
                printf(" |");
                spaces = 8;
            }
        }
    }
    printf("+/");
    remaining = 9;
    stroke = '\\';
    while (remaining--) {
        printf("%c", stroke);
        if (stroke == '/')
            stroke = '\\';
        else if (stroke == '\\')
            stroke = '/';
    }
    printf("+\n");
    return 0;
}