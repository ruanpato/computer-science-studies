#include <curses.h>
#include <stdio.h>

int main(void) {
    printf("hello from %s\n", curses_version());
    return 0;
}
